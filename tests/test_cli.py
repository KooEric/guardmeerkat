"""The guardmeerkat command line and the directory plugin built from the skill."""

import json
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "cli"))
import guardmeerkat_cli  # noqa: E402


def run(*args):
    code = "import sys; sys.path.insert(0, %r); import guardmeerkat_cli; sys.exit(guardmeerkat_cli.main())" % str(ROOT / "cli")
    return subprocess.run([sys.executable, "-c", code, *args], capture_output=True, text=True, check=False)


class CommandLineTest(unittest.TestCase):
    def test_every_command_names_a_script(self):
        for name, (script, _) in guardmeerkat_cli.COMMANDS.items():
            with self.subTest(name=name):
                self.assertTrue((guardmeerkat_cli.SCRIPTS / script).is_file())

    def test_versions_agree(self):
        manifest = json.loads((ROOT / ".claude-plugin" / "plugin.json").read_text(encoding="utf-8"))
        self.assertEqual(run("--version").stdout.strip(), "guardmeerkat " + manifest["version"])
        for script in ("skillscan.py", "liveprobe.py"):
            text = (guardmeerkat_cli.SCRIPTS / script).read_text(encoding="utf-8")
            self.assertIn('VERSION = "%s"' % manifest["version"], text)

    def test_unknown_command(self):
        done = run("nope")
        self.assertEqual(done.returncode, 2)
        self.assertIn("unknown command", done.stderr)

    def test_scan_keeps_the_verdict_exit_code(self):
        done = run("scan", str(ROOT / "examples" / "tablemate"))
        self.assertEqual(done.returncode, 1, done.stderr)
        self.assertIn("NO-GO", done.stdout)
        done = run("scan", str(ROOT / "examples" / "tablemate-fix"))
        self.assertIn(done.returncode, (0, 1), done.stderr)


class DirectoryPluginTest(unittest.TestCase):
    def test_only_markdown_json_and_images(self):
        plugin = ROOT / "directory" / "guardmeerkat"
        files = [p for p in plugin.rglob("*") if p.is_file()]
        self.assertTrue(files)
        for path in files:
            with self.subTest(path=path.relative_to(ROOT)):
                self.assertIn(path.suffix, {".md", ".json", ".png"})

    def test_skill_uses_the_command(self):
        skill = (ROOT / "directory" / "guardmeerkat" / "skills" / "guardmeerkat" / "SKILL.md").read_text(encoding="utf-8")
        self.assertIn("guardmeerkat scan . --history", skill)
        self.assertNotIn("python3", skill)


if __name__ == "__main__":
    unittest.main()
