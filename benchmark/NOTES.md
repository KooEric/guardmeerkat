# Benchmark notes

This is a working log, not a headline. Numbers here are small-sample and single-reviewer.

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

## Also run on the author's own projects

7 private projects, 14 leads, 0 real problems after reading the code. Those 14 false alarms
became four fixes and a regression test (`FalsePositiveTests`).
