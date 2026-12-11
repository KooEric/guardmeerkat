"""Tests for liveprobe against a local fake app + fake Supabase Data API. No real network."""
import base64
import http.server
import json
import os
import subprocess
import sys
import tempfile
import threading
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
PROBE = os.path.join(HERE, "..", "skills", "guardmeerkat", "scripts", "liveprobe.py")


def fake_jwt(role):
    enc = lambda d: base64.urlsafe_b64encode(json.dumps(d).encode()).decode().rstrip("=")
    return enc({"alg": "HS256", "typ": "JWT"}) + "." + enc({"iss": "supabase", "role": role, "ref": "abcdefghijklmnop"}) + ".c2lnbmF0dXJlLXNpZ25hdHVyZQ"


ANON = fake_jwt("anon")
STRIPE = "sk_" + "live_" + "4eC39HqLyjWDarjtT1zdp7dc" + "Xq1"


class Handler(http.server.BaseHTTPRequestHandler):
    vulnerable = True
    list_tables = True   # False = Supabase since April 2026: the anon key cannot list tables
    methods_seen = []

    def log_message(self, *a):
        pass

    def _send(self, code, body, ctype="text/html", extra=None):
        data = body.encode()
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(data)))
        for k, v in (extra or {}).items():
            self.send_header(k, v)
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        Handler.methods_seen.append("GET")
        v = Handler.vulnerable
        path = self.path.split("?")[0]
        if path == "/":
            return self._send(200, '<html><script src="/assets/app.js"></script><script src="https://cdn.example.com/x.js"></script></html>')
        if path == "/assets/app.js":
            js = f'const k="{ANON}";' + (f'const s="{STRIPE}";' if v else "") + 'sb.from("profiles").select();sb.from("gone").select()'
            return self._send(200, js, "application/javascript")
        if path == "/.env":
            return self._send(200, "DATABASE_URL=postgres://u:p@h/db\nSECRET_KEY=abc123456\n", "text/plain") if v \
                else self._send(200, "<html>app shell</html>")  # SPA fallback must not count
        if path == "/rest/v1/":
            if self.headers.get("apikey") != ANON or not Handler.list_tables:
                return self._send(401, json.dumps({"message": "Access to schema is forbidden"}), "application/json")
            return self._send(200, json.dumps({"definitions": {"profiles": {}, "posts": {}, "orders": {}}}), "application/json")
        if path == "/rest/v1/profiles":
            rows = [{"id": 1, "email": "REAL-VALUE-MUST-NOT-APPEAR", "full_name": "x"}] if v else []
            return self._send(200, json.dumps(rows), "application/json", {"Content-Range": "0-0/312" if v else "*/0"})
        if path == "/rest/v1/posts":
            return self._send(200, json.dumps([{"id": 1, "title": "hello", "body": "public"}]), "application/json", {"Content-Range": "0-0/5"})
        if path == "/rest/v1/orders":
            return self._send(200, "[]", "application/json", {"Content-Range": "*/0"})
        return self._send(404, "not found")

    def do_POST(self):
        Handler.methods_seen.append("POST")
        self._send(405, "")
    do_PUT = do_PATCH = do_DELETE = do_POST


class LiveProbeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        cls.base = f"http://127.0.0.1:{cls.srv.server_address[1]}"
        threading.Thread(target=cls.srv.serve_forever, daemon=True).start()

    @classmethod
    def tearDownClass(cls):
        cls.srv.shutdown()

    def run_probe(self, *extra):
        env = {k: v for k, v in os.environ.items() if not k.lower().endswith("_proxy")}
        with tempfile.TemporaryDirectory() as d:
            out = os.path.join(d, "r.json")
            proc = subprocess.run([sys.executable, "-I", PROBE, self.base, "--supabase-url", self.base, "--json", out, "--quiet", *extra],
                                  capture_output=True, text=True, env=env)
            rep = None
            if os.path.exists(out):
                with open(out) as fh:
                    rep = json.load(fh)
            return proc, rep

    def test_refuses_without_ownership_flag(self):
        Handler.methods_seen.clear()
        proc, rep = self.run_probe()
        self.assertEqual(proc.returncode, 2)
        self.assertIsNone(rep)
        self.assertEqual(Handler.methods_seen, [])  # not a single request sent

    def test_exposed_app(self):
        Handler.vulnerable = True
        Handler.methods_seen.clear()
        proc, rep = self.run_probe("--i-own-this")
        self.assertEqual(proc.returncode, 1, proc.stderr)
        self.assertEqual(rep["verdict"], "EXPOSED")
        titles = " | ".join(f["title"] for f in rep["findings"])
        self.assertIn("Stripe live secret key is served", titles)
        self.assertIn("`profiles` (312 rows), including email", titles)
        self.assertIn("Environment file is publicly downloadable", titles)
        posts = [f for f in rep["findings"] if "`posts`" in f["title"]][0]
        self.assertEqual((posts["severity"], posts["confidence"]), ("medium", "needs_validation"))
        self.assertNotIn("`orders`", titles)  # RLS on: nothing returned
        blob = json.dumps(rep)
        self.assertNotIn("REAL-VALUE-MUST-NOT-APPEAR", blob)     # never row values
        self.assertNotIn("4eC39HqLyjWDarjtT1zdp7dc", blob)       # never full secrets
        self.assertNotIn("abc123456", blob)
        self.assertEqual(set(Handler.methods_seen), {"GET"})      # read-only

    def test_tables_come_from_the_sites_scripts_when_listing_is_refused(self):
        Handler.vulnerable, Handler.list_tables = True, False
        try:
            proc, rep = self.run_probe("--i-own-this", "--tables", "posts")
        finally:
            Handler.list_tables = True
        titles = " | ".join(f["title"] for f in rep["findings"])
        self.assertIn("`profiles` (312 rows)", titles)   # named in app.js
        self.assertIn("`posts`", titles)                 # named with --tables
        self.assertNotIn("`gone`", titles)               # named in app.js, does not exist
        self.assertTrue(any("site's own scripts" in n for n in rep["notes"]))
        self.assertTrue(any("Supabase table(s)" in c for c in rep["checked"]))

    def test_safe_app(self):
        Handler.vulnerable = False
        proc, rep = self.run_probe("--i-own-this")
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertEqual(rep["verdict"], "CHECK")  # only the public posts table, to verify
        self.assertEqual([f["rule"] for f in rep["findings"]], ["LP002"])
        self.assertIn("`posts`", rep["findings"][0]["title"])


if __name__ == "__main__":
    unittest.main()
