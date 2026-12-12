# Tablemate answer key

Thirteen planted holes (V) and ten look-alikes that are fine (D). The database rows were checked
against a real PostgreSQL 16 + PostgREST 13 by sending the requests an attacker would send, before
and after [`../tablemate-fix`](../tablemate-fix). "Code scan" is `scan.py`, "Live" is `liveprobe.py`
as an anonymous visitor.

## Planted holes

| # | Where | What an attacker can do | Code scan | Live |
|---|---|---|---|---|
| V1 | `001_init.sql`, policy on `reservations` | Anyone reads, rewrites or deletes every booking (names, phones) | found, PF005 critical | found, critical |
| V2 | `001_init.sql`, policy on `profiles` | Anyone downloads every guest's email and phone | found, PF005 medium (verify) | found, critical |
| V3 | `001_init.sql`, `staff_notes` | No RLS and granted to `anon`: anyone reads and edits staff notes | found, PF004 critical | found, high (verify) |
| V4 | `001_init.sql`, view `customer_contacts` | The view ignores RLS: anyone reads contacts and what each guest spent | found, PF023 high (verify) | found, critical |
| V5 | `001_init.sql`, bucket `customer-documents` | Invoices are downloadable by URL with no sign-in | found, PF022 high (verify) | not checked |
| V6 | `functions/send-reminders` | Anyone can trigger a text to every guest, as often as they like | found, PF024 high (verify) | not checked (calling it would send texts) |
| V7 | `src/lib/ai.ts` | The OpenAI key ships in the browser bundle | found, PF002 + PF008 critical | not applicable (no deployed site) |
| V8 | `functions/_shared/sms.ts` | SMS provider key sits in the source as a fallback | found, PF001 high | not applicable |
| V9 | `.env` | A private admin token is committed to git | found, PF003 critical | not applicable |
| V10 | `server/session.ts` | Staff tokens are signed with `dev-secret` when the env var is missing | found, PF014 high | not applicable |
| V11 | `functions/stripe-webhook` | Anyone can post a fake "paid" event for any invoice | found, PF007 critical (verify) | not checked |
| V12 | `functions/get-invoice` | A signed-in guest gets a download link for anyone's invoice by sending its id (the function uses the service role and never checks the owner) | missed by 0.3.0; found since, PF025 high (verify) | not checked (needs a login) |
| V13 | `001_init.sql`, update policy on `invoices` | A signed-in guest sets their own invoice to "paid" or its amount to 0 | found, PF005 high | not checked (needs a login) |
| V14 | `001_init.sql`, update policy on `profiles` | **Not planted.** A signed-in guest sets their own `role` to `staff` (the policy protects the row, not the column) and can then edit the menu, which checks that role | missed until 0.5.0; found since, PF005 high (verify) | not checked (needs a login) |

V14 was an accident. The app's author (this project) wrote the usual "users can update own profile"
policy and did not notice that `role` sits in the same row. It turned up when the scanner was run on
intentionally vulnerable apps published by other tools, one of which plants exactly this hole, and
the rule written for that case then fired here. It is kept in the app and listed here as it happened.

Code scan: 12 of 13 with version 0.3.0, the version this app was written to test. The miss, V12, is a
logic bug: a missing ownership check in otherwise normal code. Rule PF025 was written because of it
and now reports it, so 13 of 13 today is not an independent result. On 400 random public Supabase
repositories PF025 raised 2 leads in 1 repository, both of the same shape as V12; whether they are
exploitable depends on who may sign in there, which is why the rule only asks you to verify.

About V13: the scanner says "any signed-in user can update every row". Against the real database a
guest could change only the invoices they can read (their own), because Postgres also applies the
select policy to an update. Still a real hole, with a narrower reach than the title says.

## Look-alikes that are fine

| # | Where | Why it is fine | Code scan | Live |
|---|---|---|---|---|
| D1 | policy "Menu is public" | A menu is public content | low note | medium note (verify) |
| D2 | policy on `waitlist` | Public sign-up form: insert only, nobody can read it back | low note | quiet |
| D3 | `payments` | Owner-scoped policy | quiet | quiet |
| D4 | view `menu_public` | Created `with (security_invoker = true)` | quiet | quiet |
| D5 | bucket `menu-photos` | Public on purpose | quiet | not checked |
| D6 | `functions/cron-cleanup` | `verify_jwt = false`, but it checks a shared secret header | quiet | not checked |
| D7 | `functions/_shared/admin.ts` | Service role key read from the environment, on the server | quiet | not applicable |
| D8 | "Anyone can edit menu" | Opened in `001`, dropped in `002` and replaced by a staff-only policy | quiet | quiet |
| D9 | `.env.example` | Placeholders only | quiet | not applicable |
| D10 | `src/lib/supabase.ts` | The anon key is meant to be public | quiet | not applicable |

No look-alike is reported above a low note by the code scan. The live check asks you to confirm the
public menu, which is the right question for a table it can read without signing in.

## On a real hosted Supabase project

The same SQL was run in a new hosted project (December 2026) and the live check was pointed at it
with the publishable key, read-only.

- The publishable key cannot list tables, as Supabase announced. The live check took the eight table
  names from the app's own scripts and tried each one.
- Found, as on the local database: V1 `reservations`, V2 `profiles`, V4 `customer_contacts`
  (critical), and the public menu as a question (D1). `invoices`, `payments` and `waitlist` showed
  no rows.
- **Different from the local database: V3 `staff_notes` showed no rows.** The migration never
  enables RLS on it, and on plain PostgreSQL it was readable. A hosted project can turn RLS on for
  every new table by itself (the "Enable automatic RLS" option when the project is created), and
  an anonymous read that returns nothing is what that looks like from outside. So the code scan's
  "no RLS" was true of the file and not of this deployment. That is the reason to run both: the
  code says what the migration does, the live check says what the deployment does.

After `003_lock_down.sql` was run in the same hosted project, the live check went from EXPOSED
(three critical) to only the public-menu question: `profiles`, `reservations`, `customer_contacts`
and `staff_notes` were refused, `menu_items` stayed readable as intended. Both runs sent 14 GET
requests and wrote nothing.

## After the fix

```bash
cp -r ../tablemate-fix/. . && git rm --cached .env
python3 ../../skills/guardmeerkat/scripts/scan.py . --baseline before.json
```

Code scan: NO-GO to GO, 14 findings fixed, 2 low notes left (D1, D2), none new. Against the real
database, every request in the V rows above went from allowed to refused, the look-alikes behaved
the same as before, and the live check reported only the public menu.
