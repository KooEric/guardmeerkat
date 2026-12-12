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

## Run 6 (2026-12-12): looking for weak spots with public data (version 0.5.0)

Four questions, all answered by reading public code. Nothing here was sent to anyone's live app.
Malicious samples were handled as text and never run.

### 6a. Does the skill check accuse ordinary repositories?

110 public repositories: the 40 most-starred with a skill or plugin topic, the 30 most-starred MCP
servers, and 40 skill repositories created Oct-Nov 2026 drawn at random (seed 20261213).

| | CLEAN | REVIEW | DO-NOT-TRUST |
|---|---|---|---|
| 0.4.1 | 36 | 34 | **39** (and 1 crash) |
| 0.5.0 | 80 | 30 | **0** |

All 39 were false alarms. Causes, in order: attack strings in tests and READMEs (a scanner's own
fixtures, a security course), `curl … | sh` for well-known installers, unpinned `npx` MCP packages
rated as certain, Persian and emoji zero-width joiners read as hidden text, HTML comments in
templates. Fixes: scan only what the agent reads (each `SKILL.md` and the files beside it, commands,
hooks, configs, shipped scripts); known installers and unpinned packages are low notes; DO-NOT-TRUST
needs either one unmistakable line or two signs that fit together (SK010); REVIEW needs a
medium-or-higher lead. Also found: a JSON file nested a few thousand levels deep crashed the
scanner, which would have let a hostile package switch the install-time check off. Fixed.

### 6b. Does it catch real malicious skills?

| Set | Size | 0.4.1 | 0.5.0 |
|---|---|---|---|
| Real malicious skills, collected from a public registry by a security vendor's research team | 45 | 0 DO-NOT-TRUST, 5 REVIEW, **40 CLEAN** | **45 DO-NOT-TRUST** |
| Synthetic malicious skills from a public governance benchmark (templated) | 171 | 159 CLEAN | 24 DO-NOT-TRUST, 141 REVIEW, 6 CLEAN |
| Benign skills from the same benchmark | 180 | 180 CLEAN | 180 CLEAN |
| Snapshots of official and verified skills | 1,000 | not measured | 958 CLEAN, 42 REVIEW, 0 DO-NOT-TRUST |
| Versions of skills from sources labelled malicious (labels mostly unverified, per the dataset's own notes) | 196 | not measured | 40 DO-NOT-TRUST, 70 REVIEW, 86 CLEAN |

The 0.4.1 rules looked for prompt-injection wording. The real campaign used none: an ordinary skill
with a "prerequisite" section telling the user to download and run a program from a free-hosting
page, a paste site or a password-protected archive. Rule SK011 was written after reading those 45
samples, so **45 of 45 is an in-sample result**, not a forecast for the next campaign. The 6
synthetic misses are skills whose only fault is a hardcoded example credential or a vaguely worded
persona. For the last row, 27 missed "new" versions were diffed against their previous version; most
showed no instruction a code reader could call malicious, and they were not investigated further.

### 6c. Does the app check find holes that other people planted?

Several security tools publish an intentionally vulnerable app with a list of what is wrong with it.
Thirteen such repositories were scanned; eight of them (Next.js or React Native on Supabase) list
their holes precisely, 42 in total. Nobody on this project wrote them, so this is the first miss
measurement that is independent of our own demo.

| | Holes found |
|---|---|
| 0.4.1 | **12 of 42**; 4 of the 13 apps were given GO |
| 0.5.0 | 27 of 42 (in-sample: the new checks were written after reading these apps) |

What the misses showed, and what changed:

- **A comment could switch a rule off.** "the Stripe-Signature header is never checked" in a comment
  matched the pattern that looks for a signature check; the same for "no rate limit" and for a
  comment about the owner. Comments are now stripped before a rule decides that a check exists.
- **"Is signed in" written as a condition** (`auth.role() = 'authenticated'`, `auth.uid() is not
  null`) is now treated like `to authenticated using (true)`. On the 400-repository sample of run 2
  this found 7 more repositories with such policies (53 policies), 4 of them newly NO-GO. Three were
  read: one says in a comment "we assume any authenticated user is an admin", one has a public
  sign-up page.
- **New checks:** a policy that trusts `user_metadata`; a profile row where users can edit their own
  `role`, `plan` or `credits` (PF005); the amount to charge taken from the request (PF026); an admin
  API route on the service role key with no caller check (PF027); a `security definer` function that
  returns whole rows by an argument (PF028); a storage policy that opens a bucket to every signed-in
  user (PF022); CORS that echoes the request's origin (PF010); RLS that is enabled only in a
  hand-run SQL file outside the migrations (PF004).
- **Sample sizes for the new checks, on the 400 repositories:** role column 20 leads in 18
  repositories (12 read before the last tightening: 9 were a user table with an own-row update
  policy and a role, plan or tier column; 3 were other tables and are now excluded);
  `security definer` 4 leads in 4 (the first draft raised 234 in 53 and the second 46 in 20, mostly
  yes/no helpers and functions that publish a safe part of a table on purpose; those are now a low
  note); storage policy 5 in 5; price-from-request 0; admin route 0. Verdicts on the 400:
  GO 282 → 269, CHECK 83 → 92, NO-GO 35 → 39. On the 200 non-Supabase repositories of run 5:
  unchanged except one new lead.
- **Found in our own demo.** The role-column check fired on `examples/tablemate`: a guest can set
  their own `role` to `staff`. Nobody planted it. It is now V14 in the answer key.

Still missed (15 of 42): logic that needs understanding of the app (a transfer function that trusts
`from_user_id`, a team policy whose `exists(...)` is not tied to the row, an insert policy that lets
a user add themselves to any team, an AI tool that acts on an id chosen by the model), a total taken
from the request and stored without a payment call, stored XSS, secrets written to logs, an admin
check done only in the browser, a secret that exists only in git history (the clones were shallow),
a Realtime publication on an openly readable table (reported as a low note only), a function that
returns a single number past RLS, and one app whose only hole is RLS switched off in the dashboard
with no SQL in the repository (the live check is the tool for that one).

### 6d. Firebase

80 TypeScript repositories mentioning Firebase and Firestore, created Aug-Nov 2026, drawn at random.
GO 55, CHECK 15, NO-GO 10 before; GO 55, CHECK 17, NO-GO 8 after. Two false-alarm classes fixed:
a Firebase web API key used as a fallback value was reported as a hardcoded secret (it ships in
every page by design; 3 repositories), and rules written for the local emulator or a test suite were
reported as open rules (1 repository). One class added: a write rule whose only condition is "signed
in", directly or through a helper (2 leads; one helper is named like an admin check and tests only
`request.auth != null`). The remaining 8 NO-GO: `allow read, write: if true` or an open delete in 5,
a service-account private key in the repository, a tracked `.env`, and open Supabase policies in a
repository that uses both.

### 6e. Second opinion from other scanners

- A widely used open-source skill scanner from a large vendor, default policy, static analyzers only
  (its LLM and behavioural analyzers need API keys and were not run): on the 45 real malicious
  skills it marked 0 unsafe; on 100 official skills drawn at random it marked 7 unsafe. All 7 were
  read and are ordinary code (`subprocess.run`, a `while True` loop, an `eval(user_input)` shown as
  a bad example). Ours on the same 100: 94 CLEAN, 6 REVIEW, 0 DO-NOT-TRUST. It found nothing in
  those 145 that ours should have reported and did not. This compares one mode of that tool on data
  our rules were tuned on; it is not a ranking.
- Semgrep 1.189 with the community rules for JavaScript, TypeScript and generic secrets (local copy;
  the hosted rule packs were not reachable): on four of the answer-key apps (31 planted holes) it
  reported hardcoded tokens, which touch 3 of the 31, plus style findings. General-purpose rules do
  not know Supabase policies, Stripe webhooks or service-role misuse, which is the reason this
  scanner exists; it is not a replacement for them on injection or XSS.

**Limits of run 6.** One reviewer. Every "after" number in 6b and 6c is in-sample. The answer-key
apps are small demos written to be found; real projects hide the same mistakes in more code. Samples
read per new check were 3 to 14.

## Run 7 (2026-12-13): a reading list for the agent (after 0.5.1)

The 15 planted holes that 0.5.0 still missed (6c) are of 12 kinds. Rules cannot decide them, so
`reviewmap.py` was written to tell the agent where to read and what to ask. It lists doors (routes,
server actions, edge functions, SQL functions, AI tools) and rules (policies, the tables they
trust, who can write those tables), each with a question number from SKILL.md step 3.

- **Does it point at the misses?** On the same apps, the map marks 9 of the 12 kinds with the
  right question: the transfer that trusts `from_user_id` (Q2, Q8), the team policy not tied to
  the row (Q6), the self-service membership insert (Q7), the AI tool (Q4), the total stored from
  the request (Q3), stored XSS and the logged payment event (Q5), the Realtime publication and the
  single-value `security definer` function (Q8). Not marked: an admin check done only in browser
  code, a secret that exists only in git history, RLS switched off in the dashboard.
- **In-sample, and pointing is not finding.** The hints were written after reading these apps, and
  whether an agent then confirms each hole has not been measured.
- **Noise and stability.** Run over the 600 repositories of runs 2 and 5: no errors or timeouts.
  Median 2 doors per repository, 0 with something to ask; at the 90th percentile 7 doors with a
  question. Policies that repeat a question already listed are collapsed into one line.

## Run 8 (2026-12-13): does an agent with the skill find what the scanner misses?

The first measurement of the whole skill, not only the scanner. Seven of the answer-key apps of 6c
(42 listed holes) plus one more whose list is loose were copied with everything that gives the
answer away removed: READMEs and other docs, answer files, tests and proof scripts, fixed twins,
git history, **every comment** in code and SQL, and words such as "vulnerable" in file names,
page text and package names. Eight fresh agents, one per app, were given only the copy and the
skill folder, and the instruction to do the app check as SKILL.md says (scan, verify, read with
the review map, report). They were not told the apps were built to be vulnerable, had no network,
and could not see this repository's notes. One run per app.

| On the same 42 holes, same copies | Found |
|---|---|
| Scanner alone (leads of medium or higher) | 29 |
| Agent following the skill | **41** |

- The 12 the agent added: an AI support tool acting on an order id chosen by the model, a team
  policy not tied to the row, self-service membership as owner, a `security definer` function that
  returns one number about any invoice, an order total stored from the request, stored XSS, a full
  payment event in logs, an admin check done only in the browser, an API route that trusts
  `teamId`, a service role key in a browser client that the scanner's patterns did not match, a
  Realtime-published table the scanner only noted, and a webhook with no signature check that the
  scanner missed once its comments were gone.
- The one miss: a key that exists only in git history. The copies had no history, so it could not
  be found here; `scan.py --history` is the tool for it.
- On the eighth app, the one precise hole on its list (a transfer that trusts `from_user_id`) was
  found by the agent and not by the scanner.
- Agents rejected scanner leads as well: public catalogue tables and a wildcard CORS header on a
  function that uses no cookies were listed under "checked and fine".

**Limits.** One run per app, and agents vary from run to run. Graded by one person, the author,
against each app's own list; an item counted when the report named the same place and the same
attack. The apps are small (7 to 78 files); a large codebase will be harder. The review map and
the eight questions were written after reading these same apps (run 7), so the agents were fresh
but the guide was not: this is not an out-of-sample number. The agents also reported about a dozen
problems that are on no list (for example a PATCH route that writes the whole request body to any
order); those were not verified, so nothing here says how often the agent is wrong. And the
scanner number on these stripped copies (29) is not the 27 of 6c: comments and file names are gone
and leads were counted per listed hole again.

**Fed back into the scanner (0.6.0).** Two of the twelve were plain pattern gaps, now fixed with
tests: a Stripe webhook whose file never says "stripe" (only its path does), and a service role key
imported under another name into a `'use client'` file. Re-running the 400-repository sample
changed no verdict and added no lead for either rule.

## Also run on the author's own projects

7 private projects, 14 leads, 0 real problems after reading the code. Those 14 false alarms
became four fixes and a regression test (`FalsePositiveTests`).
