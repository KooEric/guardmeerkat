#!/usr/bin/env python3
"""Post a guardmeerkat report as one pull request comment, or update the one posted before.

Used by action.yml with `comment: "true"`. Standard library only. The comment is found again by
the marker on its first line, so every push edits the same comment instead of adding a new one.

  GH_TOKEN=... python3 tools/pr-comment.py OWNER/REPO PR_NUMBER report.md
"""
import json
import os
import sys
import urllib.request

MARKER = "<!-- guardmeerkat -->"


def call(method, url, token, body=None):
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(url, data=data, method=method, headers={
        "Authorization": f"Bearer {token}", "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28", "User-Agent": "guardmeerkat-action"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read() or b"null")


def main(argv):
    if len(argv) != 4:
        sys.stderr.write(__doc__)
        return 2
    repo, number, path = argv[1], argv[2], argv[3]
    token = os.environ.get("GH_TOKEN", "")
    if not token:
        sys.stderr.write("GH_TOKEN is not set\n")
        return 1
    with open(path, encoding="utf-8") as fh:
        body = fh.read()
    if not body.startswith(MARKER):
        body = MARKER + "\n" + body
    api = os.environ.get("GITHUB_API_URL", "https://api.github.com").rstrip("/")
    issue = f"{api}/repos/{repo}/issues/{int(number)}/comments"
    for page in range(1, 11):
        comments = call("GET", f"{issue}?per_page=100&page={page}", token) or []
        for c in comments:
            if (c.get("body") or "").startswith(MARKER):
                call("PATCH", f"{api}/repos/{repo}/issues/comments/{c['id']}", token, {"body": body})
                print(f"updated {c.get('html_url')}")
                return 0
        if len(comments) < 100:
            break
    made = call("POST", issue, token, {"body": body})
    print(f"posted {made.get('html_url')}")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main(sys.argv))
    except OSError as e:
        sys.stderr.write(f"pr-comment: {e}\n")
        sys.exit(1)
