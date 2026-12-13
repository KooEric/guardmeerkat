"""Keep the quick starts aligned with the Codex marketplace."""

import json
import unittest
from pathlib import Path


class InstallGuideTest(unittest.TestCase):
    def test_codex_install_sequence(self):
        root = Path(__file__).resolve().parents[1]
        manifest = root / ".agents/plugins/marketplace.json"
        market = json.loads(manifest.read_text(encoding="utf-8"))
        plugin = market["plugins"][0]["name"]
        commands = (
            "codex plugin marketplace add Meerkatia/guardmeerkat\n"
            f"codex plugin add {plugin}@{market['name']}\n"
            "codex plugin list"
        )
        for name in ("README.md", "README.ko.md"):
            with self.subTest(name=name):
                self.assertIn(commands, (root / name).read_text(encoding="utf-8"))
