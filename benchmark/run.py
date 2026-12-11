#!/usr/bin/env python3
"""Run guardmeerkat over a list of public repos and aggregate the results.

Usage:  python3 benchmark/run.py benchmark/repos.txt
repos.txt: one `owner/repo` per line (# comments allowed).

Results are scanner *leads*, not verified vulnerabilities. Before publishing any
number, verify a sample by hand, report per-rule precision next to it, and
disclose real exposed secrets privately to the repo owner. Never name a repo
with an unfixed leak.
"""
import collections, json, os, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
SCAN = os.path.join(HERE, "..", "skills", "guardmeerkat", "scripts", "scan.py")
WORK = os.path.join(HERE, "work")


def main():
    repos = [l.split("#")[0].strip() for l in open(sys.argv[1])]
    repos = [r for r in repos if r]
    os.makedirs(WORK, exist_ok=True)
    per_rule, verdicts, rows = collections.Counter(), collections.Counter(), []
    for r in repos:
        d = os.path.join(WORK, r.replace("/", "__"))
        if not os.path.isdir(d):
            p = subprocess.run(["git", "clone", "-q", "--depth", "1", f"https://github.com/{r}", d])
            if p.returncode:
                continue
        out = d + ".json"
        subprocess.run([sys.executable, "-I", SCAN, d, "--json", out, "--quiet"])
        rep = json.load(open(out))
        verdicts[rep["verdict"]] += 1
        rules = {f["rule"] for f in rep["findings"] if f["confidence"] == "confirmed"}
        for x in rules:
            per_rule[x] += 1
        rows.append({"repo": r, "verdict": rep["verdict"], "confirmed_rules": sorted(rules)})
    n = len(rows) or 1
    summary = {"repos": len(rows), "verdicts": dict(verdicts),
               "share_with_rule": {k: round(v / n, 3) for k, v in sorted(per_rule.items())}, "rows": rows}
    json.dump(summary, open(os.path.join(HERE, "results.json"), "w"), indent=2)
    print(json.dumps({k: summary[k] for k in ("repos", "verdicts", "share_with_rule")}, indent=2))


if __name__ == "__main__":
    main()
