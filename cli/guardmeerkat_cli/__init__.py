"""The guardmeerkat command line: each scanner of the Guardmeerkat skill as a subcommand.

`guardmeerkat scan` is the skill's scan.py, `map` is reviewmap.py, `skills` is skillscan.py,
`watch` is watch.py, `live` is liveprobe.py, `prove` is prove.py and `ai` is ai.py. The wheel carries the skill's `scripts` folder
unchanged, so the command and the skill run the same code.
"""
import runpy
import sys
from pathlib import Path

_HERE = Path(__file__).resolve().parent
# Installed: the wheel puts the scripts under guardmeerkat_cli/scripts. A checkout uses the skill's.
SCRIPTS = _HERE / "scripts" if (_HERE / "scripts").is_dir() else _HERE.parents[1] / "skills" / "guardmeerkat" / "scripts"
COMMANDS = {
    "scan": ("scan.py", "pre-launch check of an app's code and config (GO / NO-GO)"),
    "map": ("reviewmap.py", "list the app's doors and database rules to read by hand"),
    "skills": ("skillscan.py", "check skills, plugins and MCP configs, installed or in a folder"),
    "watch": ("watch.py", "check only the skills, plugins and MCP configs that changed"),
    "live": ("liveprobe.py", "read-only check of your own deployed app (needs --i-own-this)"),
    "prove": ("prove.py", "replay a stranger's requests on your local Supabase database, rolled back"),
    "ai": ("ai.py", "run the full check through Claude Code or Codex (check, pr, prove, skills, fix)"),
}


def version() -> str:
    for line in (SCRIPTS / "scan.py").read_text(encoding="utf-8").splitlines():
        if line.startswith("VERSION = "):
            return line.split("=", 1)[1].strip().strip("\"'")
    return "unknown"


def usage() -> str:
    lines = ["usage: guardmeerkat COMMAND [ARGS]", "", "Commands:"]
    lines += ["  %-7s %s" % (name, about) for name, (_, about) in COMMANDS.items()]
    lines += ["", "Run guardmeerkat COMMAND --help for a command's options.", ""]
    return "\n".join(lines)


def main(argv=None) -> int:
    args = list(sys.argv[1:] if argv is None else argv)
    if not args or args[0] in ("-h", "--help", "help"):
        sys.stdout.write(usage())
        return 0
    if args[0] in ("-V", "--version", "version"):
        sys.stdout.write("guardmeerkat " + version() + "\n")
        return 0
    if args[0] not in COMMANDS:
        sys.stderr.write("guardmeerkat: unknown command %r\n\n%s" % (args[0], usage()))
        return 2
    script = SCRIPTS / COMMANDS[args[0]][0]
    sys.dont_write_bytecode = True
    sys.path.insert(0, str(SCRIPTS))
    sys.argv = ["guardmeerkat " + args[0]] + args[1:]
    try:
        runpy.run_path(str(script), run_name="__main__")
    except SystemExit as done:
        code = done.code
        if code is None:
            return 0
        if isinstance(code, int):
            return code
        sys.stderr.write(str(code) + "\n")
        return 1
    return 0
