# Guardmeerkat

**Your AI built an app. Is it safe to ship?**

Guardmeerkat is a pre-launch security check for apps built with AI tools. It looks for leaked
keys, Supabase tables without row level security, open Firebase rules, Stripe webhooks without
signature checks and paths that could run up an LLM bill, and answers GO or NO-GO. It also
checks whether a skill, plugin or MCP server is safe to install.

This package is the Guardmeerkat command line. It runs the same scanners as the Guardmeerkat
skill for Claude Code and Codex, and needs only Python 3.9 or newer.

```sh
guardmeerkat scan . --history          # code and config of the app in this folder
guardmeerkat map .                     # doors and database rules to read by hand
guardmeerkat skills                    # installed skills, plugins and MCP configs
guardmeerkat watch                     # only what changed since the last check
guardmeerkat live https://your-app.example --i-own-this   # read-only, your own deployed app
```

`scan` exits with 1 on NO-GO. `--json FILE` writes the full report. The code checks are
read-only and offline; `live` sends read-only requests to the app you own and nothing else.
See the [Guardmeerkat repository](https://github.com/Meerkatia/guardmeerkat) for the skill,
the GitHub Action and the pre-commit hook.
