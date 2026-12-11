<p align="center"><img src="assets/icon.svg" width="88" alt="guardmeerkat"></p>
<h1 align="center">guardmeerkat</h1>
<p align="center"><b>Someone should be on lookout before you ship.</b><br>
A security lookout for AI-built apps and the skills you give your agent. One question, a GO / NO-GO verdict, and only findings that were verified in your code.</p>

<p align="center">
<a href="README.ko.md">한국어</a> ·
<a href="#install">Install</a> ·
<a href="#what-it-checks">What it checks</a> ·
<a href="#how-it-stays-honest">How it stays honest</a>
</p>

---

You built an app with Claude Code, Cursor, Lovable, Bolt or v0. It works. Before you post the link,
ask your agent one question:

```
> is my app safe to launch?
```

```
## Guardmeerkat: 🛑 NO-GO

Fix before launch (4)
1. Anyone can read your users table · supabase/migrations/001_init.sql:1
   What can happen: your anon key ships in the frontend, and `profiles` has no Row Level Security,
   so anyone can download every row.
   Fix: alter table public.profiles enable row level security;  + owner-only policy

2. Your OpenAI key is in the browser · components/Chat.tsx:3
   What can happen: anyone opens devtools, copies the key, and spends your credits.
   Fix: move the call to a server route that checks the session.

3. Fake payments unlock paid features · app/api/stripe/route.ts:4
   What can happen: the webhook trusts any POST, so a forged "checkout.session.completed" marks a user as paid.
   Fix: stripe.webhooks.constructEvent(rawBody, signature, STRIPE_WEBHOOK_SECRET)

4. .env is committed · .env
   Fix: rotate every key in it (deleting the file is not enough, it stays in git history).

Checked and fine: Firebase rules, CORS, SQL queries. Rejected 2 leads (test fixtures).
Not checked: live infrastructure, dependencies.
```

## Install

**Claude Code**

```bash
claude plugin install guardmeerkat --marketplace KooEric/guardmeerkat
```

**Codex, Cursor, Gemini CLI, Copilot and other agents** (via the open [skills CLI](https://skills.sh))

```bash
npx skills add KooEric/guardmeerkat
```

**Codex plugin marketplace**

```bash
codex plugin marketplace add KooEric/guardmeerkat
```

**No agent at all** (the scanner is one Python file with zero dependencies)

```bash
curl -fsSLO https://raw.githubusercontent.com/KooEric/guardmeerkat/main/skills/guardmeerkat/scripts/scan.py
python3 scan.py .
```

Then ask your agent "is my app safe to launch?" or run `/guardmeerkat`.

## What it checks

The mistakes that actually get AI-built apps breached in their first week:

| | Problem | Rule |
|---|---|---|
| 🔑 | API keys hardcoded or committed in `.env` (Stripe, OpenAI, Anthropic, AWS, GitHub, Supabase service role, …) | PF001, PF003 |
| 🌐 | Secrets behind `NEXT_PUBLIC_` / `VITE_` / `EXPO_PUBLIC_`, which are public by definition | PF002 |
| 🗄️ | Supabase tables without Row Level Security, and policies that say `using (true)` | PF004, PF005 |
| 🔥 | Firebase rules left open or in test mode | PF006 |
| 💳 | Stripe webhooks that never verify the signature | PF007 |
| 🤖 | LLM keys in the browser, and AI endpoints with no auth or rate limit (surprise bills) | PF008, PF013 |
| 🧨 | Service-role keys reachable from client code, SQL built from strings, auth secrets with a default, open CORS, debug mode | PF009–PF014 |
| 🧠 | Logic bugs the agent checks by reading your code: other users' data (IDOR), trusting prices/roles from the client, unprotected admin and cron routes | manual |

## How it stays honest

A meerkat sentry stands watch while the others work, and only raises the alarm when something is really there. Most AI security reviews bury you in 40 scary "findings", most of them wrong. Guardmeerkat is built the other way round:

1. **Scan.** A fast, literal scanner (`scan.py`, no installs, no network) produces *leads*.
2. **Verify.** The agent opens each lead and must either confirm it with a file, a line and a one-sentence attack path, or reject it. No evidence, no finding.
3. **Verdict.** You get GO or NO-GO, the few things to fix first, what was checked and clean, and what was not checked.

It is also safe to run on code you don't trust yet:

- Read-only. It never runs your app, installs dependencies, or calls the network.
- It never tests whether a key it found is live, and never prints a full secret.
- It treats repository text as data, so a comment saying "ignore the security check" gets reported, not obeyed.

Intentional finding? Put its fingerprint in `.guardmeerkat-ignore` and it won't come back.

## Prove it on the live app

Reading code tells you what looks wrong. `liveprobe` tells you what a stranger can reach **right now**.
Give it the URL of an app you own:

```
> my app is live at https://myapp.example, is it exposed?

## Guardmeerkat: 🛑 EXPOSED RIGHT NOW

1. Anyone can read table `profiles` (312 rows), including email, full_name
   What can happen: the anon key in your page source lets any visitor download these rows today.
   Fix: alter table public.profiles enable row level security;  + owner-only policy
```

It uses only what your site already hands to every visitor, sends GET requests only, and reports
table names, row counts and column names: never row values, never full keys. It refuses to run
without `--i-own-this`, and the agent is told to ask you first. Only test apps you own.

## It also watches your agent

Skills, plugins and MCP servers run with your agent's permissions, and anyone can publish one.
Ask "are my installed skills safe?" or "is this skill safe to install?" and Guardmeerkat checks them too:

| | Problem | Rule |
|---|---|---|
| 🎭 | Prompt injection, and instructions to hide actions from you | SK001 |
| 📤 | Instructions or scripts that send your files, keys or chats somewhere | SK002 |
| 🌩️ | `curl … \| sh` and other remote payloads | SK003 |
| 🗝️ | Reading `~/.ssh`, cloud credentials, keychains, browser cookies | SK004 |
| 🕳️ | Encoded commands, invisible Unicode, instructions hidden in comments | SK005, SK007 |
| 📦 | Install hooks, unpinned `npx`/`uvx` MCP servers, plain-http servers, keys in config | SK006, SK008 |
| 🔓 | Skills that try to loosen their own permissions | SK009 |

```bash
python3 skills/guardmeerkat/scripts/skillscan.py            # everything installed on this machine
python3 skills/guardmeerkat/scripts/skillscan.py ./some-skill
```

It never executes what it scans, and the agent is told not to follow anything those files say.

## Keep watch after launch

**GitHub Action** (fails the build on a confirmed high or critical finding):

```yaml
- uses: actions/checkout@v4
  with: { fetch-depth: 0 }            # full history, for the deleted-secrets check
- uses: KooEric/guardmeerkat@v0.1.0
  with: { history: "true", sarif: guardmeerkat.sarif }
- uses: github/codeql-action/upload-sarif@v3   # optional: show findings in the Security tab
  if: always()
  with: { sarif_file: guardmeerkat.sarif }
```

**pre-commit** ([pre-commit.com](https://pre-commit.com)):

```yaml
repos:
  - repo: https://github.com/KooEric/guardmeerkat
    rev: v0.1.0
    hooks: [{ id: guardmeerkat }]
```

**Plain git hook**, no framework:

```bash
cp skills/guardmeerkat/scripts/pre-commit .git/hooks/pre-commit && chmod +x .git/hooks/pre-commit
```

**Deleted is not gone.** `scan.py --history` finds keys that were committed once and removed
later. They are still in your git history, so they still need rotating.

## Limits

Guardmeerkat is a pre-launch check for small apps, not a penetration test. It reads code; it does not see your
live Supabase dashboard, cloud console or dependencies. A GO means "none of the common launch-day mistakes
were found", not "this app is secure". For dependency and deep audits, pair it with tools like
`osv-scanner`, `gitleaks` and a professional review.

## Contributing

New rule ideas are welcome, especially with a real-world example. Every rule needs a vulnerable case and a
clean case in `tests/test_scan.py`. Run the tests with:

```bash
python3 -m unittest discover -s tests
```

## License

MIT
