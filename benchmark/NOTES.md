# Benchmark notes

This is a working log. Every number here is single-reviewer and comes from reading code, not from testing live systems.

## Run 1 (2026-12-11): 160 public repos

**Sample.** 160 public JavaScript/TypeScript repos created in 2026, found through GitHub
repository search for AI-built app stacks (Supabase, Firebase, Stripe, LLM SDKs, Lovable/Bolt
style projects). 8 turned out to be security tools whose rule data looks like findings; they are
excluded below, leaving **152 apps**. The sample is search-selected, so it is not representative
of all AI-built apps.

**What happened.**

| | NO-GO verdicts | of which real after reading the code |
|---|---|---|
| First run of the scanner | 60 | 14 |
| After fixing what the false alarms taught us | 16 (apps only) | 14 real, 1 unclear, 1 false |

So the first version was right about one NO-GO in four. The fixes that came out of reading every
confirmed finding:

- `.env` files that hold only public values (Supabase URL, publishable/anon key) are not a leak.
  This alone was 17 false alarms: Lovable-style projects commit exactly that file.
- RLS switched on in a loop (`execute format('alter table %I enable row level security')`)
  is still RLS. Three large schemas were flagged table by table.
- Policies granted `to service_role` or a custom database role are not reachable from the browser.
- `insert ... with check (true)` for anonymous users is usually a public form. It is now a
  question for the agent to verify, not a verdict.
- SQL comments, non-`public` schemas, test files and intentionally vulnerable demo folders.
- `allow get: if true` with listing denied is a share-by-link design.

**What the 14 real ones were** (by problem, a repo can have more than one):

- anonymous or any-signed-in-user write access through `using (true)` policies: 9
- an LLM key shipped to the browser (`dangerouslyAllowBrowser`, `REACT_APP_`/`EXPO_PUBLIC_` key): 3
- a secret behind a public env prefix (push secret, service-role key): 2
- Firestore rules open to everyone: 1

14 of 152 is 9%. Treat that as "roughly one in ten in this sample had a serious problem visible
in the code alone", nothing stronger.

**Limits.** One reviewer read the evidence; nothing was tested against a live system and no key
was ever used. Verdicts on policy intent ("is this table meant to be public?") are judgement calls.
Repositories are not named here; owners of the affected ones should be told privately first.

## Run 2 (2026-12-11): 400 repos drawn at random

**Sample.** Run 1 was picked by search terms, so this one removes the picking. `sample.py` draws
30 days at random (fixed seed) between 2026-06-01 and 2026-11-30, lists every public TypeScript
repository created on those days that matches "supabase" (4,384 repos), drops those under 50 KB
or over 200 MB, and draws 400 at random. (The actual draw also excluded the repos already used in
run 1; that list is not published, so a re-run of the script differs by a few repos.) All 400 cloned and scanned;
the scanner recognised a Supabase app in 351 of them.

**Verdicts.**

| | NO-GO | share of 400 |
|---|---|---|
| Scanner as released in v0.1.0 | 62 | 15.5% |
| After the fixes below | 32 | 8.0% |

**What the 32 are**, after reading the code behind each one:

| What the code shows | repos |
|---|---|
| A policy lets **anyone on the internet** update or delete every row of a table the app really uses (no later migration removes it) | 13 |
| A policy lets **any signed-in account** update or delete every row. 8 of these apps have a sign-up, magic-link or OAuth flow in their own code; for the other 3 it depends on a project setting the repo does not show | 11 |
| An LLM key, or a shared "app secret", shipped inside the browser or mobile bundle | 2 |
| A hard-coded fallback for the auth secret (`process.env.JWT_SECRET \|\| "..."`): forgeable sessions if the variable is ever unset | 4 |
| Unclear: open policy on a cache table nothing reads from the client; open policies in an app that talks to Postgres directly | 2 |

Read strictly, 15 of 400 (3.8%) had a hole that needs no account and no luck; counting the apps
where signing up is all it takes, 23 of 400 (5.8%).

**What the 30 wrong verdicts taught the scanner** (each is now a regression test):

- A later migration that drops the policy or the table wins over the earlier one that opened it.
- The words `for all` inside a policy's *name* ("Enable read access for all users") are not `FOR ALL`.
- Missing RLS is only a verdict when the SQL also grants the table to `anon`/`authenticated`.
  Supabase stopped exposing new tables to the Data API by default (new projects from
  2026-05-30, every project from 2026-10-30), so without a `GRANT` the repo alone cannot say
  whether the table is reachable. It is now a lead to verify, and `revoke all ... from anon,
  authenticated` clears it.
- With `enable_signup = false` in `supabase/config.toml`, "any signed-in user" means invited staff.
- Empty slots in a committed `.env.local`, a regex that strips a PEM header, a Firebase database
  URL, `if resource.data.published == true`, vendored agent skills and CI files.
- `dangerouslyAllowBrowser` where every user types in their own key.

**Limits.** Still one reviewer. Nothing was tested against a live system, and no key or database
was touched, so "anyone can" means "the committed SQL says anyone can". Only repos the scanner
flagged were read: this measures how often a NO-GO is right, not how many problems it misses.
"Matches supabase, TypeScript, created in these six months" is a slice of AI-built apps, not all
of them. Repositories are not named; their owners have not been contacted.

## Run 3 (2026-12-12): what does it miss, and are the "verify" leads worth reading?

Run 2 only measured how often a NO-GO is right. This pass used the same 400 repositories to look
at the other two questions.

**1. What the scanner missed.** Two independent nets were dragged over all 400 repos and
everything they caught that the scanner had not reported was read:

- A deliberately loose set of patterns for each existing rule (any `using (true)` write policy
  in any `.sql` file, any `dangerouslyAllowBrowser`, any public-prefixed provider key, any Stripe
  event handler without `constructEvent`, ...). 164 hits; the scanner already had or had correctly
  dismissed all but one: an open policy in a hand-run migration kept under `docs/`. SQL under
  `docs/` is now read, as a lead.
- [gitleaks](https://github.com/gitleaks/gitleaks) 8.30 on the same 400 repos: 515 findings in
  91 repos. Its provider-specific hits (Stripe, AWS, GitHub, Google) were all test fixtures, demo
  keys or public-by-design Firebase keys, and 282 of its 384 generic hits sat in tests, docs and
  examples. Two repos were real and the scanner had missed both: live-looking keys hardcoded as
  the fallback of an environment variable (`Deno.env.get("X") || "<key>"`). That pattern is now
  a rule, and it masks the value in its own output.

So against these two nets: 3 real misses in 400 repos, all fixed. Anything neither net can see
(logic bugs, IDOR) is still unmeasured.

**2. Problem classes that had no rule at all.** The same sweep counted Supabase patterns the
scanner did not know about. Three were common enough and bad enough to add, as leads to verify:

| New rule | What it is | Repos (of 400) |
|---|---|---|
| PF023 | A view without `security_invoker`: it runs as its owner and returns rows RLS would hide | 16 |
| PF022 | A storage bucket created `public` whose name says it holds documents, attachments, chats | 6 |
| PF024 | An edge function with `verify_jwt = false` and no check of its own: anyone can run it | 3 |

One candidate was rejected: `SECURITY DEFINER` functions without an auth check matched 589 times
in 55 repos, far too many to be useful without a better signal.

**3. Are the "verify" leads worth a reader's time?** A sample of each rule's leads was read.

| Rule (verify level) | Before | What reading a sample showed | After |
|---|---|---|---|
| PF009 service role "in client code" | 80 leads, 39 repos | 0 of 14 real: all were the correct server-only admin client, comments or docs | Fires only in a `"use client"` file: 0 leads |
| PF005 read/insert `using (true)` | 587 leads, 128 repos | about 4 of 24 worth attention; the rest were public content and contact forms | Judged by the table's columns: 82 leads at medium or above in 50 repos, the other 505 are low-severity notes |
| PF011 SQL interpolation | 36 leads, 11 repos | about 2 of 11 plausible; the rest were scripts, generated bundles, identifiers, placeholder lists | 14 leads, 4 repos |
| PF013 AI endpoint without auth | 20 leads, 16 repos | about half had auth through an imported guard or their own header check | 8 leads, 7 repos |

A low-severity note no longer turns a GO into a CHECK. Across the sample, CHECK verdicts went
from 166 to 82, and a CHECK repo has a median of 1.5 leads to verify.

**4. The live check against a real database.** `liveprobe` had only ever met a fake server. It
was run against a real PostgreSQL 16 behind a real PostgREST 13 (the server Supabase's Data API
is built on) with five tables in five states: no RLS, RLS with no policy, RLS with a public-read
policy, RLS with an open `for all` policy, and no RLS but not granted. It classified all five
correctly and changed no rows. It also exposed a real defect: since April 2026 Supabase refuses to
list tables to the anon key, which is how the probe found its targets, so on a current project it
would have checked nothing. It now takes table names from the site's own scripts and `--tables`.

**Final state on the 400:** GO 283, CHECK 82, NO-GO 35 (the 32 of run 2, plus the two hardcoded-key
repos and one more fallback secret).

**Limits.** Same single reviewer. The "verify" samples are small (11 to 24 leads per rule). The
new rules PF022 to PF024 were spot-checked, not fully reviewed.

## Run 4: the ownership-check rule (version 0.4.0)

The demo app with an answer key (`examples/tablemate`) showed the scanner missing a signed-in user
fetching another user's invoice through a service-role function. Rule PF025 was written for that
shape and run over the same 400 repositories.

- First draft: 16 leads in 10 repositories. All 16 were read: about 4 were plausible, the rest were
  admin-only routes, endpoints that are public on purpose (order tracking, calendar feeds,
  unsubscribe links) or code that checked the owner through a second client.
- After requiring a sign-in check in the file and skipping admin routes: 2 leads in 1 repository,
  both the same shape as the planted bug. Whether they are exploitable depends on who may sign in
  to that app, so the rule stays at "verify".
- State on the 400 with 0.4.0: GO 282, CHECK 83, NO-GO 35.

**Limits.** Two leads is too few to state a precision, and the rule only sees Supabase service-role
code that looks rows up by `id`. Ownership bugs in other shapes are still left to the manual review.

## Run 5: beyond Supabase (version 0.4.0)

200 public repositories created June to November 2026, 50 each for Django, Convex, Clerk and Expo,
drawn at random (seed 20261212, six random days, repository search by keyword and language).

| Stack | First pass | After fixes |
|---|---|---|
| Django | NO-GO 28, CHECK 5, GO 17 | NO-GO 7, CHECK 26, GO 17 |
| Convex | CHECK 35, GO 15 (157 leads) | CHECK 13, GO 37 (18 leads in 11 repositories) |
| Clerk | NO-GO 2, CHECK 13, GO 35 | NO-GO 1, CHECK 11, GO 38 |
| Expo | NO-GO 1, CHECK 5, GO 44 | unchanged |

What reading the hits showed, and what changed:

- **Django.** 21 of the 28 NO-GO were the `django-insecure-` key that `startproject` writes. It is
  a real hole only if that settings file is deployed, which the scanner cannot know, so it is now
  "verify" instead of a certain finding; a key that the same file overrides from the environment is
  skipped. `DEBUG = True` appeared 111 times in 29 repositories because course repositories hold a
  settings file per chapter: the same finding in more than three files is now reported once.
- **Convex.** The rule only knew six helper names. A sample of 14 leads showed most files did check
  the caller through their own helper (`requireCurrentUser`, `verifyAuth`, `assertAdmin`, an access
  code argument). The rule now recognises helper naming patterns and secret or session arguments,
  reports an app with no sign-in anywhere once as a low note, and rates read-only files low. In a
  second sample of 12, the leads that looked real were all mutations or actions: upload URLs and
  inserts with no caller check, an action returning another organisation's stored secrets by id,
  actions that spend LLM credits.
- **Expo and Clerk.** Few leads; nothing changed.

**Limits.** Samples of 12 to 14 leads, one reviewer, code reading only, and the remaining 18 Convex
leads were not all re-read after the last change. Keyword search finds repositories that mention a
stack, so some sampled repositories barely use it (41 of 50 "django" repositories were recognised
as Django projects, 40 of 50 for Convex, 38 for Clerk, 33 for Expo).

## Also run on the author's own projects

7 private projects, 14 leads, 0 real problems after reading the code. Those 14 false alarms
became four fixes and a regression test (`FalsePositiveTests`).
