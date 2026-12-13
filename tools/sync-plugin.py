#!/usr/bin/env python3
"""Copy the skill and hooks into plugins/guardmeerkat, the folder the Claude plugin directory reads.

skills/guardmeerkat and hooks/ stay the only places to edit. Run this after changing them;
`--check` fails when the copy is out of date or the plugin version differs from the root
manifest, and CI runs that. The plugin folder leaves out tests, examples and benchmarks,
whose sample secrets would otherwise be scanned as part of the plugin.

The directory re-reviews every text change in the plugin folder, so a skill edit that
lands here needs a deliberate new version in the directory.
"""
import argparse
import filecmp
import json
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PLUGIN = ROOT / "plugins" / "guardmeerkat"
COPIES = (
    (ROOT / "skills" / "guardmeerkat", PLUGIN / "skills" / "guardmeerkat"),
    (ROOT / "hooks", PLUGIN / "hooks"),
)
SKIP = shutil.ignore_patterns("__pycache__", "*.pyc", ".*")


def files(base: Path) -> set:
    return {
        p.relative_to(base).as_posix()
        for p in base.rglob("*")
        if p.is_file() and "__pycache__" not in p.parts and not p.name.startswith(".") and p.suffix != ".pyc"
    }


def drift() -> list:
    problems = []
    for source, copy in COPIES:
        want, have = files(source), files(copy) if copy.exists() else set()
        for name in sorted(want ^ have):
            problems.append(f"{copy.relative_to(ROOT)}/{name}: {'missing' if name in want else 'extra'}")
        for name in sorted(want & have):
            if not filecmp.cmp(source / name, copy / name, shallow=False):
                problems.append(f"{copy.relative_to(ROOT)}/{name}: differs from {source.relative_to(ROOT)}")
    root_version = json.loads((ROOT / ".claude-plugin" / "plugin.json").read_text())["version"]
    plugin_version = json.loads((PLUGIN / ".claude-plugin" / "plugin.json").read_text())["version"]
    if root_version != plugin_version:
        problems.append(f"plugin version {plugin_version} != root manifest {root_version}")
    return problems


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--check", action="store_true", help="report drift; change nothing")
    if parser.parse_args().check:
        problems = drift()
        for line in problems:
            print(line, file=sys.stderr)
        if problems:
            print("run: python3 tools/sync-plugin.py", file=sys.stderr)
        return 1 if problems else 0
    for source, copy in COPIES:
        shutil.rmtree(copy, ignore_errors=True)
        shutil.copytree(source, copy, ignore=SKIP)
    print(f"copied into {PLUGIN.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
