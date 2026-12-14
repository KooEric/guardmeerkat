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
