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

## Also run on the author's own projects

7 private projects, 14 leads, 0 real problems after reading the code. Those 14 false alarms
became four fixes and a regression test (`FalsePositiveTests`).
