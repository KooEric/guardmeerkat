"""Tests for ai.py: the prompts it writes and the agent command lines it builds. No agent is run:
fake `claude` and `codex` programs record what they were given."""
import json
import os
import shutil
import stat
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
AI = os.path.join(HERE, "..", "skills", "guardmeerkat", "scripts", "ai.py")
DEMO = os.path.join(HERE, "..", "examples", "tablemate")
FAKE = """#!{python}
import json, os, sys
with open(os.environ["FAKE_OUT"], "w") as fh:
    json.dump({{"argv": sys.argv[1:], "cwd": os.getcwd()}}, fh)
print("## Guardmeerkat: GO")
"""


class AiTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.bin = os.path.join(self.tmp, "bin")
        os.makedirs(self.bin)
        self.record = os.path.join(self.tmp, "argv.json")

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def fake(self, *names):
        for name in names:
            p = os.path.join(self.bin, name)
            with open(p, "w") as fh:
                fh.write(FAKE.format(python=sys.executable))
            os.chmod(p, os.stat(p).st_mode | stat.S_IEXEC)

    def run_ai(self, *args):
        env = {"PATH": self.bin + os.pathsep + "/usr/bin:/bin", "FAKE_OUT": self.record, "HOME": self.tmp}
        return subprocess.run([sys.executable, "-I", AI, *args], capture_output=True, text=True, env=env)

    def recorded(self):
        with open(self.record) as fh:
            return json.load(fh)

    def test_every_task_prompt_keeps_the_evidence_rule(self):
        for task in ("check", "pr", "prove", "fix"):
            p = self.run_ai(task, DEMO, "--print")
            self.assertEqual(p.returncode, 0, task)
            self.assertIn("No evidence, no finding", p.stdout, task)
            self.assertIn("file:line", p.stdout, task)
        self.assertIn("--diff develop", self.run_ai("pr", DEMO, "--print", "--base", "develop").stdout)
        self.assertIn("Write the final answer in Korean", self.run_ai("check", DEMO, "--print", "--lang", "Korean").stdout)
        self.assertIn("Still open", self.run_ai("check", DEMO, "--print").stdout)

    def test_without_an_agent_it_prints_the_prompt(self):
        p = self.run_ai("check", DEMO)
        self.assertEqual(p.returncode, 0)
        self.assertIn("Paste this into your agent", p.stderr)
        self.assertIn("pre-launch security check", p.stdout)

    def test_claude_runs_read_only_in_the_project(self):
        self.fake("claude", "codex")
        out = os.path.join(self.tmp, "report.md")
        p = self.run_ai("check", DEMO, "--out", out)
        self.assertEqual(p.returncode, 0, p.stderr)
        rec = self.recorded()
        argv = rec["argv"]
        self.assertEqual(os.path.realpath(rec["cwd"]), os.path.realpath(DEMO))
        self.assertEqual(argv[argv.index("--permission-mode") + 1], "dontAsk")
        allowed = argv[argv.index("--allowedTools") + 1:]
        self.assertNotIn("Edit", allowed)
        self.assertNotIn("Write", allowed)
        self.assertTrue(all(t in ("Read", "Grep", "Glob") or t.startswith("Bash(") for t in allowed), allowed)
        with open(out) as fh:
            self.assertIn("GO", fh.read())

    def test_fix_may_edit_and_codex_gets_a_matching_sandbox(self):
        self.fake("claude", "codex")
        self.run_ai("fix", DEMO)
        argv = self.recorded()["argv"]
        self.assertEqual(argv[argv.index("--permission-mode") + 1], "acceptEdits")
        self.assertIn("Edit", argv)
        self.run_ai("check", DEMO, "--agent", "codex")
        argv = self.recorded()["argv"]
        self.assertEqual(argv[:3], ["exec", "--sandbox", "read-only"])
        self.run_ai("fix", DEMO, "--agent", "codex")
        self.assertEqual(self.recorded()["argv"][2], "workspace-write")


if __name__ == "__main__":
    unittest.main()
