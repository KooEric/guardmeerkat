# Holdout run: frozen before it was run

Every earlier miss measurement (runs 6 to 8) was in-sample: the checks were written after reading
the same apps. This file fixes, **before any scanner touches them**, a set of apps that no rule was
written from, and the rule for grading them. It is committed on its own; the results are added in a
later commit, once, and nothing in the scanner may change because of them until a new holdout set
replaces this one.

## How the apps were chosen

On 2026-12-14 a GitHub repository search for intentionally vulnerable Supabase, Firebase, Next.js,
Stripe, LLM and "vibe-coded" apps returned 36 public repositories. An app is in the set only if:

1. **It publishes its own list of planted holes**, precise enough to grade (file, table or route).
2. **It is an app of the kind Guardmeerkat says it checks**: a web app on Supabase or a
   Supabase-like backend, with keys, database rules, storage, payments or an AI route.
3. **It cannot be one of the apps the rules were tuned on.** Runs 6 to 8 did not record their app
   list. What they did record: the eight graded apps were all Next.js or React Native on Supabase,
   and the holes they describe (a transfer that trusts `from_user_id`, team policies, a Realtime
   publication, an AI support tool acting on an order id, an invoice-number `security definer`
   function, an API route trusting `teamId`, an admin check by email domain, payment events in
   logs). So every Next.js or React Native app is left out, and so is every app whose code has
   one of those shapes.

| In the set | Commit | Stack | Answer list |
|---|---|---|---|
| [vibeshield-sec/vibeshield-rls-demo](https://github.com/vibeshield-sec/vibeshield-rls-demo) | `b632671` | React + Supabase, multi-tenant | README "Answer key": 7 holes, 2 look-alikes |
| [zadvorny-oleksiy/supabase-security-audit](https://github.com/zadvorny-oleksiy/supabase-security-audit) at tag `v0-vulnerable` | `4ba9040` | Vite + React + Supabase | README "What was wrong": F1 to F15 |
| [yoanbernabeu/SupatestVibeDemo](https://github.com/yoanbernabeu/SupatestVibeDemo) | `38da506` | Vite + React + Supabase | README "Failles volontaires": 1 to 9 |
| [rheono/tallybird](https://github.com/rheono/tallybird) | `0fa6ef7` | Vite + React + its own Supabase-style server | README "What each hole is": 1 to 6 |

37 listed holes, 2 look-alikes.

Left out (32 of the 36):

- 18 Next.js or React Native apps, the profile of the tuning set: Berakhah/shopfast-demo,
  Beyond-The-Brackets/bookly-demo, CodeRafay/web-vulnerability-serverless, HW006-J/rls-red-alert-demo-target,
  Johnnydtech/door-demo, Meetrao/vibecheck-sarif-test, SuperRedHat/secure-code-review-demo,
  adamlaurencik/supabase-rls-demo, asyntheticai/vibe-app-security-demo, audit0/auditai-playground,
  audit0/demo-vulnerable-invoices, djonovic/supabase-security-audit-demo, donovankdon/leakydemo,
  jaurakunal/isitsecure-testbed, joelmbaka/vulnerable-bank, launchsafedev/vulnshop-demo,
  thecipherxpro/cipherx-vulnerability-lab, zephosdev/notely-broken-on-purpose.
- 4 with one of the shapes above: panietoar/clinicbook-demo (admin check by email domain, stored
  XSS and logged payment events, exactly run 8's list), nmduc22112007-design/rls-lab (team policies,
  Realtime), mikebillnova-create/ai-app-security-check (a transfer), cal-me-j/tenant-isolation-lab
  (tenant policies).
- 10 without a precise list, or not this kind of app: HackrowdSec/vibe-coded-labs (no answers
  published), vollh4rD/Damn-Vulnerable-Firebase-App and DragonJAR/DVVCA (categories only),
  AMEINo96/SecureEvent (Flask), chukfinley/insecure-supabase-test (Flutter), D2theG/toxic-vapors
  (infrastructure code), Chechene953/tenantleak-benchmark (a benchmark harness),
  Elsuen0/supabase-audit-demo, jramos0/cuboai-student-lab and runaway0508/mani-sample-vibe-fix
  (a schema snippet, a two-file lab, and build bugs rather than security holes).

## How it is graded

- **Scanner**: `scan.py APP --history` (full git history of the frozen commit), Guardmeerkat as of
  the commit that adds this file. Its rules are those of release 0.6.1. Run once per app.
- A listed hole counts as **found** when a lead of medium or higher names the same file, or the
  same table, policy, bucket, function or key, and the same problem. A low note on it counts as
  **noted**, not found. Leads on a listed look-alike at medium or higher count as **false alarms**.
- **prove**: where the app's SQL can be replayed on PostgreSQL 16 with the Supabase roles of
  `tests/fixtures/supabase-roles.sql`, `prove.py` is run once, and a database hole counts as
  **proven** when the proof shows the attack the list describes. If the SQL cannot be replayed
  unchanged, that is reported, not worked around.
- Holes that live only in a dashboard setting (password length, sign-up switch) stay in the count
  and are reported as such: a code scan cannot see them.
- One grader (Claude, for this project), reading each app's own list. The verdict for every hole is
  written down with the lead that matched it, so anyone can re-grade.

## Result (run once, 2026-12-14)

Scanner run on the four frozen commits with `--history`, at commit `8568eff` (rules of 0.6.1).
Each app took under 0.3 seconds. The `prove` part was not run: this environment refused to load
the apps' downloaded SQL into a database, so no database hole here is "proven".

| | Listed holes | Found | Noted (low) | Missed | Scanner verdict |
|---|---|---|---|---|---|
| vibeshield-rls-demo | 7 | 5 | 1 | 1 | CHECK |
| Clientdesk (supabase-security-audit, v0-vulnerable) | 15 | 6 | 1 | 8 | NO-GO |
| VulnBlog (SupatestVibeDemo) | 9 | 1 | 1 | 7 | CHECK |
| Tallybird | 6 | 0 | 0 | 6 | GO |
| **Total** | **37** | **12** | **3** | **22** | |

**12 of 37 (32%) found by the scanner alone.** Five of the 37 live only in dashboard settings
(VulnBlog 4 to 8: a bucket, user enumeration, Realtime, password strength, open sign-up) and have no
trace in the repository; counting only holes with code or SQL behind them, 12 of 32 (38%).
The two look-alikes (vibeshield's public `categories` read and its server-side service-role key)
drew no lead above a low note: 0 false alarms.

For comparison, the in-sample numbers in the README (27 of 42 for the scanner, 41 of 42 with an
agent) were measured on the apps the checks were written from. This is what the scanner does on
apps it has not seen.

### Every hole

**vibeshield-rls-demo** (`b632671`)
1. `audit_logs` readable by every signed-in user: noted, PF005 low (`001:112`).
2. `profiles` update without `with check` (set own role): found, PF005 high (`001:100`).
3. `get_my_org_id()` security definer without a fixed `search_path`: missed.
4. `organizations` member-only policy overridden by `using (true)`: found, PF005 medium (`002:54`).
5. `invoices` readable across tenants: found, PF005 medium (`002:28`).
6. `subscriptions` without RLS: found, PF004 high (`002:36`).
7. Stripe webhook with `verify_jwt = false` and no signature check: found, PF007 critical (`stripe-webhook/index.ts:43`).
Look-alikes: `categories` public read, low note only; service-role key in the edge function, no lead.

**Clientdesk** (`4ba9040`, tag `v0-vulnerable`)
- F1 service-role key behind `VITE_`: found, PF002 critical (`src/lib/supabaseAdmin.ts:6`).
- F2 `invoices` without RLS: found, PF004 critical.
- F3 `clients` readable by every signed-in user: found, PF005 medium.
- F4 users promote themselves to admin: found, PF005 high (`role` in `profiles`).
- F5 `admin_platform_stats()` security definer with no role check: missed (takes no argument, so PF028 does not look at it).
- F6 public `project-files` bucket with a `for all` storage policy and no role: missed.
- F7 guessable invoice links: missed (logic).
- F8 public "mark as paid" writes any column of `invoices`: missed as its own problem (the table's missing RLS is F2).
- F9 `get_revenue_stats(p_owner)` trusts the owner id from the browser: noted, PF028 low.
- F10 view without `security_invoker`: found, PF023 high.
- F11 `send-invoice` edge function callable by anyone: found, PF024 high.
- F12 stored XSS through Markdown notes: missed.
- F13 no validation in the database or forms: missed.
- F14 6-character passwords and no email confirmation in `supabase/config.toml`: missed (no rule reads those settings).
- F15 `.env` in git history: missed. The key in it is Supabase's public local-development key, which the scanner skips on purpose.

**VulnBlog** (`38da506`)
1. `articles` update by anyone (`using (author_id is not null or author_id is null)`): missed; the always-true condition was not recognised.
2. `articles` delete by anyone, same condition: missed.
3. Unpublished articles readable: noted, PF005 low (`articles` readable by anyone).
4. to 8. Public `avatars` bucket, user enumeration, unauthenticated Realtime, weak passwords, open sign-up: missed; none has SQL or config in the repository.
9. `profiles` readable by anyone, emails included: found, PF005 high (`:43`).

**Tallybird** (`0fa6ef7`). Its backend is its own Supabase-style Node server, not Supabase SQL.
1. AI key in the bundle through `VITE_AI_API_KEY`: missed (the name does not say which provider).
2. A table without row-level checks in the server's data API: missed.
3. Invoice by id with no owner check (`/api/invoices/:id`): missed.
4. Admin routes open to any signed-in user: missed.
5. Public, listable file bucket: missed.
6. AI route usable as a free proxy: missed.

### What it says

- The scanner is strongest where the README says it is: Supabase SQL and keys in Supabase-shaped
  apps (11 of its 12 finds are in vibeshield's and Clientdesk's SQL and keys). It is weak on
  conditions that are always true but not written as `true`, on storage policies, on settings in
  `config.toml`, and on any backend that is not Supabase (Tallybird: 0 of 6, verdict GO).
- Most misses are the kind the agent's reading pass and `prove` exist for. Neither was measured
  here, so this file makes no claim about them.
- Under the rule above, these misses cannot be turned into rules until a new frozen set exists to
  measure the result.
