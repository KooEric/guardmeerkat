#!/usr/bin/env python3
"""Write directory/guardmeerkat, the plugin submitted to the Claude plugin directory.

The directory takes Markdown, JSON and images only from organizations without Verified
status, so this plugin carries no scripts and no hooks. Its skill is skills/guardmeerkat's
SKILL.md and references with each `python3 ".../scripts/NAME.py"` turned into the matching
command of the guardmeerkat PyPI package (cli/guardmeerkat_cli), which runs the same scripts.
The plugin at the repository root, which marketplaces install, keeps the scripts and hooks.

skills/guardmeerkat stays the only place to edit. Run this after changing it; `--check` fails
when the directory skill or its version is out of date, and CI runs that. The directory
re-reviews every text change in the plugin folder, so a change that lands there needs a
deliberate new version in the directory.
"""
import argparse
import json
import re
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "skills" / "guardmeerkat"
PLUGIN = ROOT / "directory" / "guardmeerkat"
SKILL = PLUGIN / "skills" / "guardmeerkat"
MANIFEST = PLUGIN / ".claude-plugin" / "plugin.json"
COMMANDS = {"scan": "scan", "reviewmap": "map", "skillscan": "skills", "watch": "watch", "liveprobe": "live"}
# Sentences of SKILL.md about the bundled scripts and hooks, and what the directory skill says
# instead. Each must appear exactly once, so editing one in skills/guardmeerkat fails the
# check until this table follows it.
REWRITES = [
    (
        "Run the bundled scanner from the project root (Python 3, no installs needed):",
        "Run the guardmeerkat program from the project root:",
    ),
    (
        "If `CLAUDE_SKILL_DIR` is not set, use the path of the directory that contains this SKILL.md.\n"
        "If Python is missing, skip to step 2 and do the checks in `references/checks.md` by hand.",
        "If the command is not found, tell the user that guardmeerkat is a separate program that must\n"
        "already be on their computer, and that the Guardmeerkat project's own documentation explains\n"
        "how to get it. Do not try to get it yourself: skip to step 2 and do the checks in\n"
        "`references/checks.md` by hand.",
    ),
    (
        "**Installed as a plugin, this mode also runs by itself.** A hook runs `scripts/watch.py` when a\n"
        "session starts and after install commands; it scans only what is new or changed. When its message\n"
        "appears in your context, treat it as a lead like any other: tell the user what was flagged, then\n"
        "verify it by reading the files as in step 2 before calling anything unsafe. To run it by hand:\n"
        '`python3 "${CLAUDE_SKILL_DIR:-.}/scripts/watch.py"`.',
        "**To check only what changed,** run `guardmeerkat watch`: it scans only the skills, plugins and\n"
        "MCP configs that are new or changed since its last run. Treat what it flags as a lead like any\n"
        "other: tell the user what was flagged, then verify it by reading the files as in step 2 before\n"
        "calling anything unsafe.",
    ),
]
COMMAND = re.compile(r'python3 "\$\{CLAUDE_SKILL_DIR:-\.\}/scripts/([a-z]+)\.py"')
LEFTOVERS = ("python3", "CLAUDE_SKILL_DIR", "scripts/", "bundled", "${")


def directory_text(text: str, name: str) -> str:
    if name == "SKILL.md":
        for old, new in REWRITES:
            if text.count(old) != 1:
                raise SystemExit("SKILL.md no longer has, exactly once: " + old[:60] + "...")
            text = text.replace(old, new)
    text = COMMAND.sub(lambda m: "guardmeerkat " + COMMANDS[m.group(1)], text)
    for left in LEFTOVERS:
        if left in text:
            raise SystemExit(f"{name} still has {left!r} after the directory rewrite")
    return text


def wanted() -> dict:
    files = {"SKILL.md": SOURCE / "SKILL.md"}
    for path in sorted((SOURCE / "references").glob("*.md")):
        files["references/" + path.name] = path
    return {name: directory_text(path.read_text(encoding="utf-8"), name) for name, path in files.items()}


def present() -> set:
    if not SKILL.is_dir():
        return set()
    return {p.relative_to(SKILL).as_posix() for p in SKILL.rglob("*") if p.is_file()}


def root_version() -> str:
    return json.loads((ROOT / ".claude-plugin" / "plugin.json").read_text(encoding="utf-8"))["version"]


def drift() -> list:
    want, have = wanted(), present()
    problems = [f"{SKILL.relative_to(ROOT)}/{name}: {'missing' if name in want else 'extra'}" for name in sorted(set(want) ^ have)]
    problems += [
        f"{SKILL.relative_to(ROOT)}/{name}: differs from skills/guardmeerkat"
        for name in sorted(set(want) & have)
        if (SKILL / name).read_text(encoding="utf-8") != want[name]
    ]
    plugin_version = json.loads(MANIFEST.read_text(encoding="utf-8"))["version"]
    if plugin_version != root_version():
        problems.append(f"directory plugin version {plugin_version} != root manifest {root_version()}")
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
    shutil.rmtree(SKILL, ignore_errors=True)
    for name, text in wanted().items():
        target = SKILL / name
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(text, encoding="utf-8")
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    manifest["version"] = root_version()
    MANIFEST.write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"wrote {PLUGIN.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
