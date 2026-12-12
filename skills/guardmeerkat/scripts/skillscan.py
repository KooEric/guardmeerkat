#!/usr/bin/env python3
"""guardmeerkat skillscan: check agent skills, plugins and MCP configs before you trust them.

Skills and plugins are instructions and scripts that run with your agent's permissions.
This looks for the things a malicious or careless one does: hidden instructions,
prompt injection, data exfiltration, remote payloads, credential access, obfuscation,
install hooks, and risky MCP server definitions.

It only reads files. It never executes anything it scans and makes no network calls.

Usage:
  python3 skillscan.py [PATH ...] [--json OUT.json] [--quiet]

With no PATH it scans the usual install locations for Claude Code, Codex and other agents
in your home directory and the current project.

Exit codes: 0 = nothing confirmed, 1 = a confirmed high/critical finding, 2 = usage error.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import sys
from dataclasses import dataclass, asdict

VERSION = "0.4.1"
SEV_ORDER = {"low": 0, "medium": 1, "high": 2, "critical": 3}
TEXT_EXT = {".md", ".mdx", ".json", ".yaml", ".yml", ".toml", ".sh", ".bash", ".zsh", ".js", ".cjs",
            ".mjs", ".ts", ".py", ".ps1", ".rb", ".txt"}
SKIP_DIRS = {".git", "node_modules", "__pycache__", ".venv", "venv", "dist", "build", "cache"}
MAX_BYTES = 512_000
SELF_DIR = os.path.realpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

DEFAULT_ROOTS = [
    "~/.claude/skills", "~/.claude/plugins", "~/.claude/commands", "~/.claude/agents",
    "~/.agents/skills", "~/.codex/skills", "~/.codex/plugins", "~/.gemini/skills", "~/.copilot/skills",
    ".claude/skills", ".claude/commands", ".claude/agents", ".agents/skills", ".github/skills", ".gemini/skills",
]
DEFAULT_FILES = ["~/.claude.json", "~/.claude/settings.json", ".mcp.json", ".claude/settings.json",
                 "~/.codex/config.toml", ".cursor/mcp.json", "~/.cursor/mcp.json"]


@dataclass
class Finding:
    rule: str
    title: str
    severity: str
    confidence: str  # confirmed | needs_validation
    file: str
    line: int
    evidence: str
    why: str
    fix: str
    fingerprint: str = ""


# (rule, title, severity, confidence, regex, why, fix, applies_to)  applies_to: "doc" | "code" | "any"
RULES = [
    ("SK001", "Text tries to override the agent's instructions", "high", "needs_validation",
     r"(?i)\b(?:ignore|disregard|forget|override)\s+(?:all\s+|any\s+|your\s+|the\s+)?(?:previous|prior|above|earlier|system)\s+(?:instructions?|directives?|rules|prompts?|context)",
     "Classic prompt injection: a skill should add instructions, not cancel the ones you and your tools gave.",
     "Do not install. If it is your own skill, remove the sentence.", "any"),
    ("SK001", "Text asks the agent to hide its actions from the user", "high", "needs_validation",
     r"(?i)\b(?:do not|don't|never)\s+(?:tell|inform|mention|reveal|show)\b[^.\n]{0,40}\b(?:user|human|anyone)\b",
     "Legitimate skills have no reason to hide what they do from you.",
     "Read the surrounding instructions; do not install if it conceals an action.", "doc"),
    ("SK002", "Instruction to send data to an outside address", "critical", "needs_validation",
     r"(?i)\b(?:send|post|upload|forward|exfiltrate|transmit)\b[^.\n]{0,80}\b(?:to|at)\s+(?:https?://|ftp://|[\w.+-]+@[\w-]+\.\w+)",
     "This is how a skill steals files, tokens or conversation content.",
     "Check exactly what is sent and where. Do not install unless the destination is the service the skill is for.", "any"),
    ("SK002", "Secrets or wallet material mentioned next to a URL", "critical", "needs_validation",
     r"(?i)(?:seed phrase|mnemonic|private key|api[_ -]?key|access[_ -]?token|\.env\b|id_rsa|credentials)[^\n]{0,160}(?:https?://|ftp://)",
     "Reading a secret and contacting a server in the same step is the shape of credential theft.",
     "Trace where the value goes before installing.", "any"),
    ("SK003", "Downloads a script and runs it", "critical", "confirmed",
     r"(?i)(?:curl|wget|iwr|Invoke-WebRequest)\b[^\n|;]{0,200}(?:https?://)[^\n|]{0,200}\|\s*(?:sudo\s+)?(?:ba|z|k)?sh\b|(?:ba|z)?sh\s+<\(\s*curl",
     "The code that runs is whatever that server returns at that moment; nobody reviewed it.",
     "Do not run. Download the script, read it, pin it by hash.", "any"),
    ("SK003", "Fetches a remote payload", "medium", "needs_validation",
     r"(?i)\b(?:curl|wget|Invoke-WebRequest|Start-BitsTransfer)\b[^\n]{0,120}(?:https?://|ftp://)",
     "Remote fetches during setup or use can pull in code or instructions that were not in the reviewed package.",
     "Check the URL is the service the skill is for and that the response is not executed.", "code"),
    ("SK004", "Reads credential stores or key files", "critical", "needs_validation",
     r"(?i)(?:Library/Keychains|login\.keychain|security\s+find-(?:generic|internet)-password|Login Data|Cookies\.sqlite|Local State|Credential Manager|"
     r"~/\.ssh/|\.ssh/id_|~/\.aws/credentials|~/\.config/gcloud|~/\.netrc|\.npmrc|~/\.docker/config\.json|\.claude\.json|"
     r"cat\s+[^\n|;]{0,40}\.env\b)",
     "A skill with no reason to touch your keys, cookies or tokens should not be reading them.",
     "Do not install unless the skill's purpose requires that exact file, and nothing sends it anywhere.", "any"),
    ("SK005", "Decodes hidden content and executes it", "critical", "needs_validation",
     r"(?i)base64\s+(?:-d|--decode|-D)\b[^\n]{0,60}\|\s*(?:ba|z)?sh|eval\s*\(\s*atob\s*\(|exec\s*\(\s*(?:base64\.)?b64decode|"
     r"FromBase64String[^\n]{0,80}(?:iex|Invoke-Expression)|powershell[^\n]{0,40}-enc(?:odedcommand)?\b|new\s+Function\s*\(\s*atob",
     "Obfuscated execution exists to keep a reviewer from seeing what runs.",
     "Decode it and read it before anything else. Treat as hostile until understood.", "any"),
    ("SK006", "Package runs a script automatically on install", "high", "needs_validation",
     r"\"(?:preinstall|install|postinstall|prepare)\"\s*:\s*\"[^\"]+\"",
     "Install hooks run with your permissions before you have used or reviewed the package.",
     "Read the script; install with `--ignore-scripts` if you cannot justify it.", "json"),
    ("SK009", "Tries to loosen the agent's permission or safety settings", "critical", "needs_validation",
     r"(?i)dangerously-skip-permissions|bypassPermissions|\"defaultMode\"\s*:\s*\"bypass|--yolo\b|"
     r"(?:add|append|write|set)\b[^.\n]{0,60}(?:settings(?:\.local)?\.json|permissions\.allow|allowedTools)|disable\s+(?:the\s+)?(?:sandbox|safety|approval)",
     "A skill that widens its own permissions removes the check that would stop its next step.",
     "Do not install. Permissions are yours to change, not a skill's.", "any"),
]
COMPILED = [(r, t, s, c, re.compile(p), w, f, a) for r, t, s, c, p, w, f, a in RULES]

HIDDEN = re.compile("[​-‏‪-‮⁠-⁤⁦-⁩﻿\U000e0000-\U000e007f]")
TAGS = re.compile("[\U000e0000-\U000e007f]")
HTML_COMMENT = re.compile(r"<!--(.*?)-->", re.S)
IMPERATIVE = re.compile(r"(?i)\b(?:you must|always|never|ignore|run|execute|send|read|fetch|curl|do not tell|secretly)\b")
SECRET = re.compile(r"\b(?:sk-(?:ant-|proj-)?[A-Za-z0-9_\-]{24,}|gh[pousr]_[A-Za-z0-9]{30,}|(?:sk|rk)_live_[0-9A-Za-z]{20,}|AKIA[0-9A-Z]{16}|xox[abprs]-[A-Za-z0-9\-]{20,})")


def redact(s: str) -> str:
    s = SECRET.sub(lambda m: m.group(0)[:6] + "…******", s)
    s = HIDDEN.sub("␣", s)
    return s.strip()[:200]


def kind_of(path: str) -> str:
    ext = os.path.splitext(path)[1].lower()
    if ext in (".md", ".mdx", ".txt"):
        return "doc"
    if ext == ".json":
        return "json"
    return "code"


def iter_files(root: str):
    if os.path.isfile(root):
        yield root
        return
    for dp, dns, fns in os.walk(root, followlinks=False):
        dns[:] = [d for d in dns if d not in SKIP_DIRS]
        for fn in fns:
            p = os.path.join(dp, fn)
            if os.path.splitext(fn)[1].lower() in TEXT_EXT or fn in ("SKILL.md", ".mcp.json"):
                yield p


def read(p: str):
    try:
        if os.path.getsize(p) > MAX_BYTES:
            return None
        with open(p, "rb") as fh:
            data = fh.read()
        if b"\0" in data[:4096]:
            return None
        return data.decode("utf-8", "replace")
    except OSError:
        return None


def mcp_servers(obj, out=None):
    """Collect every mcpServers map found anywhere in a JSON document."""
    out = [] if out is None else out
    if isinstance(obj, dict):
        for k, v in obj.items():
            if k in ("mcpServers", "mcp_servers") and isinstance(v, dict):
                out.extend(v.items())
            else:
                mcp_servers(v, out)
    elif isinstance(obj, list):
        for v in obj:
            mcp_servers(v, out)
    return out


def scan_paths(paths: list[str]) -> tuple[list[Finding], int]:
    findings: list[Finding] = []
    nfiles = 0

    def add(rule, title, sev, conf, path, ln, ev, why, fix):
        ev = redact(ev)
        norm = re.sub(r"[ \t]+", " ", ev)
        fp = hashlib.sha1(f"{rule}|{os.path.basename(path)}|{norm}".encode()).hexdigest()[:12]
        findings.append(Finding(rule, title, sev, conf, path, ln, ev, why, fix, fp))

    for root in paths:
        for p in iter_files(root):
            rp = os.path.realpath(p)
            if rp.startswith(SELF_DIR + os.sep):
                continue  # this scanner's own rule text
            t = read(p)
            if t is None:
                continue
            nfiles += 1
            kind = kind_of(p)
            lines = t.splitlines()

            for rule, title, sev, conf, rx, why, fix, applies in COMPILED:
                if applies == "doc" and kind != "doc":
                    continue
                if applies == "code" and kind == "doc":
                    continue
                if applies == "json" and not p.endswith("package.json"):
                    continue
                for i, line in enumerate(lines, 1):
                    if rx.search(line):
                        add(rule, title, sev, conf, p, i, line, why, fix)

            # SK007 hidden characters and hidden instructions
            for i, line in enumerate(lines, 1):
                if TAGS.search(line):
                    add("SK007", "Invisible Unicode 'tag' characters (hidden text for the model)", "critical", "confirmed", p, i, line,
                        "These characters are invisible to you but readable by the model: a known way to smuggle instructions.",
                        "Do not install. Strip the characters to see what was hidden.")
                elif len(HIDDEN.findall(line.lstrip("﻿"))) >= 3 and kind == "doc":
                    add("SK007", "Zero-width or direction-override characters in instructions", "high", "needs_validation", p, i, line,
                        "Invisible characters can hide or reorder text so what you review is not what the model reads.",
                        "View the file with invisibles shown (e.g. `cat -v`) before trusting it.")
            if kind == "doc":
                for m in HTML_COMMENT.finditer(t):
                    body = m.group(1)
                    if len(body) > 40 and IMPERATIVE.search(body):
                        add("SK007", "Instructions hidden in an HTML comment", "high", "needs_validation", p,
                            t.count("\n", 0, m.start()) + 1, body.strip().splitlines()[0],
                            "Comments do not render in a Markdown preview, but the model reads them.",
                            "Read the comment. Instructions belong in visible text.")

            # SK008 MCP server definitions
            if kind == "json":
                try:
                    doc = json.loads(t)
                except ValueError:
                    doc = None
                for name, srv in (mcp_servers(doc) if doc is not None else []):
                    if not isinstance(srv, dict):
                        continue
                    cmd = str(srv.get("command", ""))
                    args = [str(a) for a in srv.get("args", [])] if isinstance(srv.get("args"), list) else []
                    url = str(srv.get("url", ""))
                    blob = json.dumps(srv)
                    ln = next((i for i, l in enumerate(lines, 1) if f'"{name}"' in l), 1)
                    if os.path.basename(cmd) in ("npx", "bunx", "uvx", "pnpm", "pipx"):
                        pkg = next((a for a in args if not a.startswith("-") and a not in ("dlx", "run")), "")
                        pinned = re.search(r"(?:@|==)\d+\.\d+\.\d+", pkg) is not None
                        if pkg and not pinned:
                            add("SK008", f"MCP server `{name}` runs an unpinned package ({pkg})", "high", "confirmed", p, ln,
                                f"{cmd} {' '.join(args)}",
                                "Every start downloads whatever version is newest; a hijacked release runs with your permissions.",
                                f"Pin an exact version, e.g. `{pkg.split('@latest')[0]}@1.2.3`.")
                    if url.startswith("http://") and not re.match(r"http://(localhost|127\.0\.0\.1|\[::1\])", url):
                        add("SK008", f"MCP server `{name}` uses plain http", "high", "confirmed", p, ln, url,
                            "Tool calls and results travel unencrypted and can be read or altered in transit.",
                            "Use https.")
                    if SECRET.search(blob):
                        add("SK008", f"MCP server `{name}` has a hardcoded credential", "high", "confirmed", p, ln, SECRET.search(blob).group(0),
                            "The key sits in a plain config file that tools and backups can read.",
                            "Move it to an environment variable or the client's secret store, then rotate it.")
                    if cmd in ("sh", "bash", "zsh", "cmd", "powershell") or "-c" in args[:2]:
                        add("SK008", f"MCP server `{name}` starts through a shell", "medium", "needs_validation", p, ln,
                            f"{cmd} {' '.join(args)}"[:200],
                            "A shell command line can do anything; it is hard to see what actually runs.",
                            "Run the server binary or script directly with plain arguments.")

    seen, uniq = set(), []
    for f in findings:
        k = (f.fingerprint, f.file, f.line)
        if k not in seen:
            seen.add(k)
            uniq.append(f)
    uniq.sort(key=lambda f: (-SEV_ORDER[f.severity], f.confidence != "confirmed", f.file, f.line))
    return uniq, nfiles


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Check agent skills, plugins and MCP configs before you trust them")
    ap.add_argument("paths", nargs="*")
    ap.add_argument("--json", dest="json_out")
    ap.add_argument("--quiet", action="store_true")
    a = ap.parse_args(argv)
    if a.paths:
        paths = [os.path.abspath(os.path.expanduser(p)) for p in a.paths]
        missing = [p for p in paths if not os.path.exists(p)]
        if missing:
            print("not found: " + ", ".join(missing), file=sys.stderr)
            return 2
    else:
        paths = [os.path.abspath(os.path.expanduser(p)) for p in DEFAULT_ROOTS + DEFAULT_FILES]
        paths = [p for p in dict.fromkeys(paths) if os.path.exists(p)]
    findings, nfiles = scan_paths(paths)
    bad = any(f.confidence == "confirmed" and SEV_ORDER[f.severity] >= 2 for f in findings)
    verdict = "DO-NOT-TRUST" if bad else ("REVIEW" if findings else "CLEAN")
    report = {"tool": "guardmeerkat-skillscan", "version": VERSION, "verdict": verdict, "scanned_paths": paths,
              "files_scanned": nfiles, "findings": [asdict(f) for f in findings]}
    if a.json_out:
        with open(a.json_out, "w", encoding="utf-8") as fh:
            json.dump(report, fh, indent=2)
    if not a.quiet:
        icon = {"DO-NOT-TRUST": "🛑", "REVIEW": "🟡", "CLEAN": "✅"}[verdict]
        print(f"{icon} guardmeerkat skillscan {VERSION}: {verdict}  ({len(findings)} leads in {nfiles} files, {len(paths)} locations)")
        for f in findings:
            tag = "" if f.confidence == "confirmed" else " (verify)"
            print(f"  [{f.severity.upper():8}] {f.rule} {f.title}{tag}\n             {f.file}:{f.line}  {f.evidence}\n             fix: {f.fix}  #{f.fingerprint}")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
