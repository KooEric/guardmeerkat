"""Tests for the review features of scan.py: ruling a lead out with a named control, diff mode for
pull requests, the Markdown report, and the pull request comment helper. No real network."""
import http.server
import json
import os
import shutil
import subprocess
import sys
import tempfile
import threading
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
SCAN = os.path.join(ROOT, "skills", "guardmeerkat", "scripts", "scan.py")
COMMENT = os.path.join(ROOT, "tools", "pr-comment.py")
DEMO = os.path.join(ROOT, "examples", "tablemate")


def readf(path):
    with open(path, encoding="utf-8") as fh:
        return fh.read()


def git(root, *args):
    subprocess.run(["git", "-C", root, "-c", "user.email=t@example.com", "-c", "user.name=t", *args],
                   check=True, capture_output=True)


class DemoCopy(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.app = os.path.join(self.tmp, "app")
        shutil.copytree(DEMO, self.app)
        git(self.app, "init", "-q", "-b", "main")
        git(self.app, "add", "-A")
        git(self.app, "commit", "-qm", "init")

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def scan(self, *args):
        out = os.path.join(self.tmp, "report.json")
        p = subprocess.run([sys.executable, "-I", SCAN, self.app, "--json", out, *args], capture_output=True, text=True)
        report = json.loads(readf(out)) if os.path.exists(out) else None
        if os.path.exists(out):
            os.remove(out)
        return p, report

    def fp(self, report, rule, severity):
        return next(f["fingerprint"] for f in report["findings"] if f["rule"] == rule and f["severity"] == severity)


class RuleOutTests(DemoCopy):
    def test_reason_must_name_an_existing_file_and_line(self):
        _, report = self.scan("--quiet")
        fp = self.fp(report, "PF005", "low")
        for because in ("menu is public on purpose", "nope/missing.sql:3 public", "supabase/migrations/001_init.sql:99999 x"):
            p, _ = self.scan("--quiet", "--rule-out", fp, "--because", because)
            self.assertEqual(p.returncode, 2, because)
            self.assertIn("name the control", p.stderr)
        self.assertFalse(os.path.exists(os.path.join(self.app, ".guardmeerkat-ignore")))

    def test_unknown_fingerprint_and_lonely_flags_are_refused(self):
        p, _ = self.scan("--quiet", "--rule-out", "000000000000", "--because", "supabase/config.toml:1 x")
        self.assertEqual(p.returncode, 2)
        p, _ = self.scan("--quiet", "--rule-out", "000000000000")
        self.assertEqual(p.returncode, 2)

    def test_ruled_out_lead_leaves_the_findings_and_shows_its_reason(self):
        _, report = self.scan("--quiet")
        fp = self.fp(report, "PF005", "low")
        because = "supabase/migrations/001_init.sql:9 a menu is public content"
        p, after = self.scan("--quiet", "--rule-out", "#" + fp, "--because", because)
        self.assertIn(fp + "  # " + because, readf(os.path.join(self.app, ".guardmeerkat-ignore")))
        self.assertNotIn(fp, [f["fingerprint"] for f in after["findings"]])
        ruled = after["ruled_out"]
        self.assertEqual([r["fingerprint"] for r in ruled], [fp])
        self.assertEqual(ruled[0]["control"], "supabase/migrations/001_init.sql:9")
        p, _ = self.scan()
        self.assertIn("Safe because: " + because, p.stdout)

    def test_old_style_ignore_without_a_control_is_flagged_not_hidden(self):
        _, report = self.scan("--quiet")
        fp = self.fp(report, "PF005", "low")
        with open(os.path.join(self.app, ".guardmeerkat-ignore"), "w") as fh:
            fh.write(fp + "\n")
        p, after = self.scan()
        self.assertEqual(after["ruled_out"][0]["control"], "")
        self.assertIn("No named control", p.stdout)


class DiffTests(DemoCopy):
    def test_only_changed_files_are_judged(self):
        git(self.app, "checkout", "-q", "-b", "feature")
        with open(os.path.join(self.app, "server", "session.ts"), "a") as fh:
            fh.write("\n// touched\n")
        git(self.app, "commit", "-qam", "touch")
        p, report = self.scan("--diff", "main")
        self.assertEqual(report["diff"], {"base": "main", "files": 1})
        self.assertEqual({f["file"] for f in report["findings"]}, {"server/session.ts"})
        self.assertEqual(report["verdict"], "NO-GO")
        self.assertIn("Diff mode", p.stdout)

    def test_a_change_that_touches_nothing_risky_is_go(self):
        with open(os.path.join(self.app, "README.md"), "a") as fh:
            fh.write("\nmore words\n")
        p, report = self.scan("--diff", "HEAD")
        self.assertEqual((p.returncode, report["verdict"], report["findings"]), (0, "GO", []))

    def test_new_untracked_files_count_as_changed(self):
        with open(os.path.join(self.app, "src", "lib", "pay.ts"), "w") as fh:
            fh.write("const k = import.meta.env.VITE_STRIPE_SECRET_KEY\n")
        _, report = self.scan("--diff", "HEAD")
        self.assertIn("src/lib/pay.ts", {f["file"] for f in report["findings"]})

    def test_missing_base_is_a_usage_error(self):
        p, _ = self.scan("--diff", "no-such-branch")
        self.assertEqual(p.returncode, 2)


class MarkdownTests(DemoCopy):
    def test_markdown_report_has_marker_verdict_and_no_secret_text(self):
        md = os.path.join(self.tmp, "r.md")
        self.scan("--quiet", "--markdown", md)
        text = readf(md)
        self.assertTrue(text.startswith("<!-- guardmeerkat -->\n"))
        self.assertIn("Guardmeerkat: NO-GO", text)
        self.assertIn("`server/session.ts:", text)
        secrets = [ln.split("=", 1)[1].strip() for ln in readf(os.path.join(self.app, ".env")).splitlines() if "=" in ln]
        for value in secrets:
            if len(value) > 8:
                self.assertNotIn(value, text)


class FakeGitHub(http.server.BaseHTTPRequestHandler):
    comments = []
    calls = []

    def log_message(self, *a):
        pass

    def _json(self, code, obj):
        data = json.dumps(obj).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        FakeGitHub.calls.append(("GET", self.path, self.headers.get("Authorization")))
        self._json(200, FakeGitHub.comments if "page=1" in self.path else [])

    def _body(self):
        return json.loads(self.rfile.read(int(self.headers["Content-Length"])))

    def do_POST(self):
        body = self._body()
        FakeGitHub.calls.append(("POST", self.path, body["body"]))
        FakeGitHub.comments.append({"id": 7, "body": body["body"], "html_url": "x"})
        self._json(201, {"id": 7, "html_url": "x"})

    def do_PATCH(self):
        FakeGitHub.calls.append(("PATCH", self.path, self._body()["body"]))
        self._json(200, {"id": 7})


class CommentTests(unittest.TestCase):
    def setUp(self):
        FakeGitHub.comments, FakeGitHub.calls = [{"id": 3, "body": "lgtm"}], []
        self.server = http.server.HTTPServer(("127.0.0.1", 0), FakeGitHub)
        threading.Thread(target=self.server.serve_forever, daemon=True).start()
        self.tmp = tempfile.mkdtemp()
        self.md = os.path.join(self.tmp, "r.md")
        with open(self.md, "w") as fh:
            fh.write("<!-- guardmeerkat -->\n### Guardmeerkat: GO\n")

    def tearDown(self):
        self.server.shutdown()
        shutil.rmtree(self.tmp, ignore_errors=True)

    def post(self):
        env = dict(os.environ, GH_TOKEN="t0k", GITHUB_API_URL=f"http://127.0.0.1:{self.server.server_port}")
        return subprocess.run([sys.executable, "-I", COMMENT, "o/r", "5", self.md], env=env, capture_output=True, text=True)

    def test_posts_once_then_updates_the_same_comment(self):
        self.assertEqual(self.post().returncode, 0)
        self.assertEqual(self.post().returncode, 0)
        writes = [(m, p) for m, p, _ in FakeGitHub.calls if m != "GET"]
        self.assertEqual(writes, [("POST", "/repos/o/r/issues/5/comments"), ("PATCH", "/repos/o/r/issues/comments/7")])
        self.assertEqual(FakeGitHub.calls[0][2], "Bearer t0k")

    def test_without_a_token_it_fails_softly(self):
        p = subprocess.run([sys.executable, "-I", COMMENT, "o/r", "5", self.md], env={"PATH": os.environ["PATH"]},
                           capture_output=True, text=True)
        self.assertEqual(p.returncode, 1)


if __name__ == "__main__":
    unittest.main()
