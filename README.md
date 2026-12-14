<div align="center">

<a href="https://meerkatia.github.io/"><img src="assets/meerkatia.svg" width="168" alt="Meerkatia"></a>

[Install](https://meerkatia.github.io/#install) · [Demo](https://meerkatia.github.io/#demo) · [Guide](https://meerkatia.github.io/projects/guardmeerkat/)

</div>

<p align="center"><img src="assets/meerkatia.webp" width="160" height="160" alt="Meerkatia · Watchtower · Lookout"></p>
<h1 align="center">guardmeerkat</h1>
<h3 align="center">Your AI built an app. Is it safe to ship?</h3>

<p align="center"><img src="assets/terminal/guardmeerkat.gif" width="760" alt="Real Bash session: dashboard.js reads import.meta.env.VITE_STRIPE_SECRET_KEY, the scanner answers NO-GO with one critical finding, Secret exposed through public env var VITE_STRIPE_SECRET_KEY at dashboard.js:2 (PF002), explains why and how to fix it, and exits with code 1"></p>
<p align="center"><sub>A real run, recorded in Bash: a Stripe secret key in a public env var, caught as NO-GO with the file, the line and the fix. <a href="https://github.com/Meerkatia/meerkatia.github.io/tree/main/_demo/terminal">How it was recorded</a></sub></p>

<p align="center">A security lookout for AI-built apps and the skills you give your agent. One question, a GO / NO-GO verdict, and only findings that were verified in your code.</p>

<p align="center"><b>Measured on apps it had never seen:</b> 4 intentionally vulnerable apps by other authors, chosen and frozen <i>before</i> the run, run once. The scanner alone found <b>12 of their 37 listed holes</b>, raised <b>0 false alarms</b> on their look-alikes, and took under 0.3 seconds per app. <a href="benchmark/holdout.md">Every hole, graded</a></p>

<p align="center"><b>Before you need a pentest.</b> Open-source AI pentesters such as <a href="https://github.com/usestrix/strix">Strix</a> run your app in Docker with your own LLM key, and every run spends model tokens. Guardmeerkat is the step before that: free, no key, no Docker, read-only, and fast enough for every commit. For anything that handles money, do both.</p>

<p align="center">
<a href="README.ko.md">한국어</a> ·
<a href="#install">Install</a> ·
<a href="#what-it-checks">What it checks</a> ·
<a href="#how-it-stays-honest">How it stays honest</a>
</p>

<p align="center">
<a href="https://github.com/Meerkatia/guardmeerkat/actions/workflows/ci.yml"><img src="https://github.com/Meerkatia/guardmeerkat/actions/workflows/ci.yml/badge.svg" alt="CI"></a>
<a href="https://github.com/Meerkatia/guardmeerkat/releases"><img src="https://img.shields.io/github/v/release/Meerkatia/guardmeerkat" alt="release"></a>
<img src="https://img.shields.io/badge/dependencies-0-brightgreen" alt="zero dependencies">
<a href="LICENSE"><img src="https://img.shields.io/github/license/Meerkatia/guardmeerkat" alt="license"></a>
</p>

---

## Install

Choose one method below.

**Claude Code**

```bash
claude plugin marketplace add Meerkatia/skills
claude plugin install guardmeerkat@meerkatia
```

**Codex, Cursor, Gemini CLI, Copilot and other agents** (via the open [skills CLI](https://skills.sh))

```bash
npx skills add Meerkatia/guardmeerkat
```

**Codex plugin marketplace**

```bash
codex plugin marketplace add Meerkatia/skills
codex plugin add guardmeerkat@meerkatia
codex plugin list
```

Look for `installed, enabled`. If you see `not installed`, run the second command. Start a new thread in your project and ask “Is my app safe to launch?”

**Command line** (the same scanners as the `guardmeerkat` command; the Guardmeerkat plugin in the Claude directory uses it)

```bash
uv tool install guardmeerkat   # or: pipx install guardmeerkat
guardmeerkat scan . --history
```

`guardmeerkat --help` lists `scan`, `map`, `skills`, `watch`, `live`, `prove` and `ai`.

**No agent at all** (the scanner is one Python file with zero dependencies)

```bash
curl -fsSLO https://raw.githubusercontent.com/Meerkatia/guardmeerkat/main/skills/guardmeerkat/scripts/scan.py
python3 scan.py .
```

Then ask your agent "is my app safe to launch?" or run `/guardmeerkat`.

## Ask one question

You built an app with Claude Code, Cursor, Lovable, Bolt or v0. It works. Before you post the link,
ask your agent one question:

```
> is my app safe to launch?
```

```
## Guardmeerkat: NO-GO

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

## Try it in ten seconds

No install, no account, nothing sent anywhere. In your project folder:

```bash
curl -fsSL https://raw.githubusercontent.com/Meerkatia/guardmeerkat/main/skills/guardmeerkat/scripts/scan.py | python3 - .
```

<p align="center"><img src="assets/demo.gif" width="760" alt="Real guardmeerkat output on the demo app: NO-GO with eight things to fix, then after the fixes a second scan showing NO-GO to GO with 15 fixed and nothing new"></p>

That is the real output on [`examples/tablemate`](examples/tablemate), a demo app with planted holes
and a published [answer key](examples/tablemate/ANSWERS.md). Every finding names the file and line,
says what an attacker can do, and gives the fix. Likely problems that need a second look are listed
apart from the ones that are certain, and things that are probably fine are one line each.

**In-sample: scanner 29, agent 41, out of 42.** On seven intentionally vulnerable apps published by other
security tools, with every answer, comment and hint stripped out, the scanner alone found 29 of
the 42 listed holes. A fresh agent following this skill found 41; the last one exists only in git
history, which the copies did not have. One run per app, graded by the author, and the guide was
tuned on these apps: [the full method and its limits](benchmark/NOTES.md). On apps it had not
seen, the scanner's number is the one at the top: [12 of 37](benchmark/holdout.md).

**Why trust it:** it was tuned on 400 randomly drawn public Supabase projects with every NO-GO read
by hand ([numbers and limits](#tested-on-real-repositories)), and it is scored against apps whose
holes are known in advance: our own demo, and the intentionally vulnerable apps that other security
tools publish. What it still misses is written down too.

## What it checks

The mistakes that actually get AI-built apps breached in their first week:

| Area | Problem | Rule |
|---|---|---|
| Keys | API keys hardcoded or committed in `.env` (Stripe, OpenAI, Anthropic, AWS, GitHub, Supabase service role, …) | PF001, PF003 |
| Public variables | Secrets behind `NEXT_PUBLIC_` / `VITE_` / `EXPO_PUBLIC_`, which are public by definition | PF002 |
| Database | Supabase tables without Row Level Security, policies that say `using (true)` or only check "is signed in", policies that trust `user_metadata`, and profile rows where users can edit their own `role` | PF004, PF005 |
| Storage | Supabase views that skip RLS, public storage buckets holding private files, edge functions anyone can call | PF022–PF024 |
| Ownership | Server code that fetches a row by an id from the request with the service role key and never checks the owner | PF025 |
| Admin access | Admin API routes that use the service role key and never look at who is calling; `security definer` functions that hand back whole rows to any caller | PF027, PF028 |
| Pricing | Checkout code that takes the price from the browser | PF026 |
| Firebase | Firebase rules left open, in test mode, or writable by any signed-in user | PF006 |
| Payments | Stripe webhooks that never verify the signature | PF007 |
| AI usage | LLM keys in the browser, and AI endpoints with no auth or rate limit (surprise bills) | PF008, PF013 |
| Server config | Service-role keys reachable from client code, SQL built from strings, auth secrets with a default, open CORS, debug mode | PF009–PF014 |
| Frameworks | Beyond Supabase: Django `SECRET_KEY` in the repo and `@csrf_exempt`, FastAPI open CORS, Convex functions with no auth check, Clerk middleware that protects nothing, Prisma `$queryRawUnsafe`, secrets inside an Expo app config, tokens accepted without a signature check | PF016–PF021 |
| Business logic | Logic bugs no pattern can find, which the agent reads for with eight fixed questions: who is calling, whose row is this, who decided the number, what does the AI model get to choose, where does stored text end up, does the policy actually mention the row | agent review |

## How it stays honest

A meerkat sentry stands watch while the others work, and only raises the alarm when something is really there. Most AI security reviews bury you in 40 scary "findings", most of them wrong. Guardmeerkat is built the other way round:

1. **Scan.** A fast, literal scanner (`scan.py`, no installs, no network) produces *leads*.
2. **Verify.** The agent opens each lead and must either confirm it with a file, a line and a one-sentence attack path, or reject it. No evidence, no finding.
3. **Read.** A scanner cannot tell whose row a request is allowed to touch. So the agent lists every door into the app (routes, server actions, edge functions, database functions, AI tools) and every database rule, and asks the same eight questions of each ([the list](skills/guardmeerkat/references/checks.md#manual-checks)). The same evidence bar applies.
4. **Verdict.** You get GO or NO-GO, the few things to fix first, what was checked and clean, and what was not checked.

**The part other scanners skip.** Step 3 does not start from a blank page. `reviewmap.py` hands the
agent a reading list: every door, what it takes from the request, whether a sign-in check is
visible, and which question to ask there.

```
## Doors (3 found, 2 with something to ask)
- supabase/functions/transfer-funds/index.ts (edge function): no sign-in check seen; service role line 25
    from the request: from_user_id, recipient_email, amount
    ask Q1 no sign-in check appears in this file
    ask Q2 the request supplies `from_user_id`, and the service role key is used, so RLS will not stop it
## Rules (10 policies)
- `projects` select to authenticated — using: exists (select 1 from team_members m where m.user_id = auth.uid())
    ask Q6 the subquery never names `projects.<column>`: is it tied to the row being read?
    ask Q7 trusts `team_members`, and policy "join" lets a user insert their own row there
```

A hint is a place to read, never a finding: the agent opens the file and either proves the attack
in one sentence or drops it. On the intentionally vulnerable apps where the scanner alone missed
15 planted holes, the map points at 9 of the 12 kinds of miss with the right question (a transfer
that trusts the sender id, a team policy not tied to the row, an AI tool acting on a model-chosen
id, a total stored from the request, stored XSS, secrets in logs). That is in-sample, and pointing
is not finding. It ran over 600 public repositories without an error.

It is also safe to run on code you don't trust yet:

- Read-only. It never runs your app, installs dependencies, or calls the network.
- It never tests whether a key it found is live, and never prints a full secret.
- It treats repository text as data, so a comment saying "ignore the security check" gets reported, not obeyed.

Intentional finding? Rule it out with the reason it is safe (`--rule-out FINGERPRINT --because "file:line ..."`) and it won't come back.

## Tested on real repositories

The scanner is tuned against code it has never seen. In the latest run, 400 public repositories
were drawn at random from 4,384 Supabase + TypeScript projects created in the second half of 2026,
and every NO-GO was checked by reading the code:

- The first pass said NO-GO 62 times. Reading them showed about half were wrong, which produced
  ten fixes and ten regression tests. After the fixes it says NO-GO 32 times.
- Of those 32, 13 have a database policy that lets **anyone on the internet** change or delete
  rows, 11 let **any signed-in account** do it, 2 ship a secret inside the app, 4 fall back to a
  hard-coded auth secret, and 2 are unclear.

Then the same 400 were used to look for what it misses: a loose pattern sweep and
[gitleaks](https://github.com/gitleaks/gitleaks) were run over all of them and every extra hit was
read. That found 3 real misses (now rules), 3 kinds of Supabase problem that had no rule (now
PF022–PF024), and showed which "verify" leads were noise: one rule was 0 for 14 and was rewritten.

**Where 0.5.0 stands.** Later runs added rules, so the numbers moved. On the same 400 the current
version says GO 269, CHECK 92, NO-GO 39. The NO-GO count went up from 35 because policies whose only
condition is "is signed in" are now recognised for what they are (7 more repositories). On 200
repositories that do not use Supabase (Django, FastAPI, Convex, Clerk, Prisma, Expo), reading the
first results cut Django NO-GOs from 28 to 7. On 80 Firebase repositories, two kinds of false alarm
were removed and NO-GO went from 10 to 8. The skill check has its own numbers
[below](#it-also-watches-your-agent).

One reviewer, code reading only. The method, the numbers and the limits are in
[`benchmark/NOTES.md`](benchmark/NOTES.md).

## Try it on an app with a known answer

[`examples/tablemate`](examples/tablemate) is a small restaurant-booking app with 13 planted holes and 10 look-alikes that are fine, plus an [answer key](examples/tablemate/ANSWERS.md). Version 0.3.0 found 12 of the 13 and raised none of the look-alikes above a low note; the miss, a missing ownership check, led to rule PF025. The database holes were confirmed against a real PostgreSQL + PostgREST by sending the attacker's requests before and after the fix, and the live check was run on a real hosted Supabase project: three exposed tables found, none after the fix.

**And on other people's answer keys.** Several security tools publish intentionally vulnerable Supabase apps with a list of what they planted. Eight of them list 42 holes between them. Version 0.4.1 found 12 of the 42. The misses became seven new checks, and 0.5.0 finds 27; that second number is not independent, because the checks were written after reading those apps. The same checks then turned up a hole in our own demo that nobody planted (a guest can set their own `role` to staff), now listed in its answer key as V14. What is still missed: logic that needs understanding of the app (a transfer that trusts `from_user_id`, a policy whose `exists(...)` forgets the team), stored XSS, and anything that lives only in the dashboard and not in the repo. Details in [benchmark/NOTES.md](benchmark/NOTES.md), run 6.

Want something to keep or send to a teammate? `python3 scan.py . --html report.html` writes the same report as one self-contained page (no scripts, no outside requests, secrets never shown in full).

## Fix it, then prove it

Ask the agent to fix what it found. It saves the first report, applies the fixes, and scans again
against that baseline, so you see what actually changed instead of a promise:

```
Before: NO-GO  ->  After: GO
  fixed 3, remaining 0, new 0
  fixed   PF005 RLS policy lets anyone delete every row  (supabase/migrations/001_init.sql)
```

```bash
python3 skills/guardmeerkat/scripts/scan.py . --json before.json
# ...fix...
python3 skills/guardmeerkat/scripts/scan.py . --baseline before.json
```

**Safe on purpose? Say why, with a file and a line.** A lead can be ruled out only by naming the
control that makes it safe. The reason has to point at a real line of your project, or it is refused:

```bash
guardmeerkat scan . --rule-out 3c9223e8c31a --because "supabase/migrations/001_init.sql:9 the menu is public content"
```

It goes into `.guardmeerkat-ignore` with its reason, and every later report lists it under "Ruled
out on purpose" with that reason. A lead you can neither confirm nor rule out stays in the report.

## Prove it on your own machine

The scan says a policy *looks* open. `prove` asks the database. Start your local Supabase
(`supabase start` applies your migrations), then:

```
$ guardmeerkat prove .

## Guardmeerkat proof: PROVEN
Ran against the local database postgresql://127.0.0.1:54322/tm. Every attempt was rolled back; nothing was kept.

1. Anyone with your anon key can read, change, delete and add rows of `reservations`   [critical]
   anon: read 2 of 2 rows · changed 2 of 2 rows · deleted 2 of 2 rows · added a row
   stranger: read 2 of 2 rows · changed 2 of 2 rows · deleted 2 of 2 rows · added a row
   confirms PF005 #60653dc8777e  (supabase/migrations/001_init.sql:73)
   Same thing over the Data API: DELETE /rest/v1/reservations with the anon key.
...
4. A signed-in user can set `amount_cents`, `status` on their own row of `invoices`   [high]
   owner: changed `amount_cents` on their own row (to 23150) · changed `status` on their own row (to open)
   confirms PF005 #9caac7366871  (supabase/migrations/001_init.sql:78)
```

It acts as a visitor with the anon key, as a stranger who just signed up, and as the owner of a row,
and tries to read, change, delete and add rows of every table and view, with the same roles and JWT
claims as the Data API. Everything runs in one transaction that is rolled back, and empty tables get
a made-up row first (also rolled back) so there is something to reach. It accepts only a database on
this computer. Save a proof with `--json before.json`, apply your fix, and run it again with
`--baseline before.json` to see what closed. On the demo app it proves the six database holes of the
answer key, leaves the public menu and the waitlist form as notes, changes no row, and proves nothing
after the fix; CI runs that against a real PostgreSQL 16 on every push.

## Let your agent run the whole check

Rules find shapes; logic bugs need a reader. `guardmeerkat ai` hands the whole method (scan, verify
every lead, ask the eight questions of every door, report) to the coding agent you already use, with
no chat window:

```bash
guardmeerkat ai check            # is this app safe to launch?
guardmeerkat ai pr --base main   # is this branch safe to merge?
guardmeerkat ai prove            # what can a stranger do to my local database?
guardmeerkat ai skills           # are my installed skills and MCP servers safe?
guardmeerkat ai fix              # fix what it found and prove it with a second scan
```

It runs `claude -p` (Claude Code) or `codex exec` (Codex), whichever is installed. Every task but
`fix` is read-only: Claude Code may only read files and run guardmeerkat, Codex runs in its read-only
sandbox. `fix` may edit files and never commits. `--lang Korean` sets the answer's language, `--out
report.md` keeps it, and `--print` prints the prompt to paste into any other agent.

## Prove it on the live app

Reading code tells you what looks wrong. `liveprobe` tells you what a stranger can reach **right now**.
Give it the URL of an app you own:

```
> my app is live at https://myapp.example, is it exposed?

## Guardmeerkat: EXPOSED RIGHT NOW

1. Anyone can read table `profiles` (312 rows), including email, full_name
   What can happen: the anon key in your page source lets any visitor download these rows today.
   Fix: alter table public.profiles enable row level security;  + owner-only policy
```

It uses only what your site already hands to every visitor, sends read requests only, and reports
table names, row counts and column names: never row values, never full keys. It also checks your
Supabase storage buckets: which are public, and which let any visitor list every file (reported
as a count and file types, never file names). It refuses to run
without `--i-own-this`, and the agent is told to ask you first. Only test apps you own.

## It also watches your agent

Skills, plugins and MCP servers run with your agent's permissions, and anyone can publish one.
Ask "are my installed skills safe?" or "is this skill safe to install?" and Guardmeerkat checks them too:

| Area | Problem | Rule |
|---|---|---|
| Instructions | Prompt injection, and instructions to hide actions from you | SK001 |
| Data export | Instructions or scripts that send your files, keys or chats somewhere | SK002 |
| Downloads | `curl … \| sh` and other remote payloads | SK003 |
| Credentials | Reading `~/.ssh`, cloud credentials, keychains, browser cookies | SK004 |
| Obfuscation | Encoded commands, invisible Unicode, instructions hidden in comments | SK005, SK007 |
| Dependencies | Install hooks, unpinned `npx`/`uvx` MCP servers, plain-http servers, keys in config | SK006, SK008 |
| Permissions | Skills that try to loosen their own permissions | SK009 |
| Tool setup | A "required tool" to download and run first, from a paste site, free-hosting page or password-protected archive | SK011 |
| Shell access | Reverse shells and root backdoors | SK012 |
| Combined risks | Two of the above that fit together, such as "do not tell the user" plus a download | SK010 |

It reads what the agent reads (each `SKILL.md` and the files beside it, commands, hooks, MCP and plugin configs), not READMEs or tests.
Measured on public data: all 45 skills of a published collection of real malicious skills are marked DO-NOT-TRUST, and none of
110 popular or randomly chosen public skill and MCP repositories are. The limits of that measurement are in [benchmark/NOTES.md](benchmark/NOTES.md).

```bash
python3 skills/guardmeerkat/scripts/skillscan.py            # everything installed on this machine
python3 skills/guardmeerkat/scripts/skillscan.py ./some-skill
```

It never executes what it scans, and the agent is told not to follow anything those files say.

**Checked the moment it is installed.** With the Claude Code plugin, a small hook runs
`watch.py` when a session starts and after any `skills add`, `plugin install` or `mcp add`
command. It remembers a hash of everything installed and scans only what is new or changed, so a
bad skill is flagged right after it lands and a clean machine costs a few milliseconds. It is
offline and read-only; turn it off by disabling the plugin's hooks. Without the plugin:

```bash
python3 skills/guardmeerkat/scripts/watch.py     # scan what changed since the last run
```

## Keep watch after launch

**GitHub Action** (fails the build on a confirmed high or critical finding):

```yaml
- uses: actions/checkout@v4
  with: { fetch-depth: 0 }            # full history, for the deleted-secrets check
- uses: Meerkatia/guardmeerkat@v0.6.0
  with: { history: "true", sarif: guardmeerkat.sarif }
- uses: github/codeql-action/upload-sarif@v3   # optional: show findings in the Security tab
  if: always()
  with: { sarif_file: guardmeerkat.sarif }
```

The report also appears on the run's summary page.

**On pull requests: only what the change touches, as one comment.** With `diff: "true"` the Action
judges only the files the pull request changes, and with `comment: "true"` it posts the report as one
comment that it updates on every push (these two inputs are on `main` and come with the next release):

```yaml
on: pull_request
permissions: { contents: read, pull-requests: write }
jobs:
  guardmeerkat:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
        with: { fetch-depth: 0 }
      - uses: Meerkatia/guardmeerkat@main
        with: { diff: "true", comment: "true" }
```

Pull requests from forks get a read-only token, so there the comment is skipped and the run summary
still has the report. On your own machine, `guardmeerkat scan . --diff main` does the same. Save the workflow as `.github/workflows/guardmeerkat.yml` and you can show its result on your own README; the badge comes from GitHub and reflects the last real run:

```markdown
[![guardmeerkat](https://github.com/YOU/REPO/actions/workflows/guardmeerkat.yml/badge.svg)](https://github.com/Meerkatia/guardmeerkat)
```

**pre-commit** ([pre-commit.com](https://pre-commit.com)):

```yaml
repos:
  - repo: https://github.com/Meerkatia/guardmeerkat
    rev: v0.6.0
    hooks: [{ id: guardmeerkat }]
```

**Plain git hook**, no framework:

```bash
cp skills/guardmeerkat/scripts/pre-commit .git/hooks/pre-commit && chmod +x .git/hooks/pre-commit
```

**Deleted is not gone.** `scan.py --history` finds keys that were committed once and removed
later. They are still in your git history, so they still need rotating.

## Limits

Guardmeerkat is a pre-launch check for small apps, not a penetration test. A GO means "none of the common
launch-day mistakes were found", not "this app is secure".

- **It reads code.** Settings that live only in a dashboard (RLS switched off by hand, a bucket made public
  in the console) are invisible to the scan. The live check covers part of that gap (Supabase tables and storage buckets,
  Firebase database and storage), but only for the tables and buckets your site names in its scripts.
- **The scanner finds shapes, not meaning.** On four vulnerable apps it had never seen it found 12 of
  37 listed holes ([holdout](benchmark/holdout.md)); it is weakest on backends that are not Supabase,
  on always-true conditions not written as `true`, and on settings in `config.toml`. On other tools' planted holes it was tuned on, it finds 27 of 42. The 15 it
  misses are mostly logic: a transfer that trusts the sender id in the request, a team policy that forgets
  the team, an AI tool acting on an id the model chose, stored XSS. The agent's reading pass and its
  review map are aimed at exactly these: in one measured run an agent following the skill found 41 of
  the 42 (benchmark/NOTES.md, run 8). That was one run on small apps the guide was tuned on, and what
  the agent reports beyond the lists was not verified, so treat it as a strong second pair of eyes and
  not a guarantee.
- **No dependency audit.** Pair it with `osv-scanner`, and with `gitleaks` for a deeper secret sweep.
- **One reviewer** checked the benchmark results, by reading code only.

For anything that handles money or health data, get a professional review as well.

## Contributing

New rule ideas are welcome, especially with a real-world example. Every rule needs a vulnerable case and a
clean case in `tests/test_scan.py`. Run the tests with:

```bash
python3 -m unittest discover -s tests
```

## License

MIT
