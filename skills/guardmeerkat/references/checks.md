# Checks: what proves and what disproves each lead

| Rule | Problem | Confirm when | Reject when |
|---|---|---|---|
| PF001 | Hardcoded secret (also as the `\|\|` fallback of an env variable) | The value looks real and the file is tracked or shipped | Placeholder, test fixture, the local Supabase demo key, a revoked key documented as such |
| PF002 | Secret behind `NEXT_PUBLIC_` / `VITE_` / `EXPO_PUBLIC_` etc. | The variable holds a secret key (LLM, Stripe secret, service role, DB URL) | The value is public by design (publishable key, anon key, site key, IDs) |
| PF003 | `.env` committed | `git ls-files` lists it and it has real values | Only example values |
| PF004 | Supabase table without RLS | Table is in `public`, no `enable row level security` in any migration, and the table is granted to `anon`/`authenticated` (in SQL, by an older project's defaults, or the dashboard's API toggle) | The table is only reached through a server with the service role and the Data API is off, or RLS is enabled in a later migration or dashboard dump |
| PF005 | RLS policy `using (true)` | Table holds per-user or private data, especially for insert/update/delete. For `to authenticated` policies: sign-up is open | Truly public read-only data (products, prices, published posts) |
| PF005 | Policy only checks "is signed in" (`auth.role() = 'authenticated'`, `auth.uid() is not null`) | Same as `to authenticated using (true)`: sign-up is open and the rows belong to someone | Sign-up is closed and every account is staff |
| PF005 | Policy reads a role from `user_metadata` | Always: users can write their own `user_metadata` | Never; use `app_metadata` or a table users cannot change |
| PF005 | Users can change their own `role`/`plan`/`credits` | The column decides what the user may do or what they paid for, and the update policy only checks the row | A column-level grant, a trigger or a `with check` keeps the column fixed |
| PF006 | Firebase rules open | `allow read, write: if true`, test-mode date rule, or `".read": true` on non-public paths | The path is intentionally public and read-only |
| PF006 | Firebase rule lets any signed-in user write | The path holds one user's data, or the helper is named like an admin check but only tests `request.auth != null` | A shared board where every member may write |
| PF007 | Stripe webhook unverified | The handler trusts `req.json()`/`req.body` and changes paid state with no `constructEvent` | Verification happens in a shared helper or middleware (find it and cite it) |
| PF008 | LLM SDK in browser | `dangerouslyAllowBrowser: true` with the developer's own key | The user types their own key (bring-your-own-key apps): downgrade to a note |
| PF009 | service_role in client code | The admin client is importable from a client component | The file is server-only |
| PF010 | CORS any origin + credentials | Reflects origin or `*` with credentials on a cookie-auth API | Token-in-header API with no cookies |
| PF011 | SQL string interpolation | An interpolated value comes from request input | All interpolated values are constants or allow-listed identifiers |
| PF012 | Debug mode on | Production entry point hardcodes debug | Guarded by env or dev-only file |
| PF013 | AI endpoint without auth or rate limit | Anyone can POST and the server pays for tokens | Auth or limiting happens in middleware, a wrapper, or the platform (cite it) |
| PF014 | Auth secret fallback | `process.env.JWT_SECRET \|\| 'dev-secret'` reachable in production | Fallback only in test config |
| PF015 | Secret still in git history | The key was committed in any reachable commit | It was a placeholder; the user confirms it has been rotated |
| PF016 | Django `SECRET_KEY` hardcoded / `ALLOWED_HOSTS = ['*']` | The settings module is the one production loads | A dev-only settings file that production never imports |
| PF017 | `@csrf_exempt` | The view changes state and is authenticated by cookie | A webhook that verifies the sender's signature, or a token-authenticated API |
| PF018 | Convex function with no auth check | The function reads or writes per-user data and nothing in its call chain checks `ctx.auth` | The check lives in a shared helper or custom function wrapper (cite it); the data is public |
| PF019 | Clerk middleware protects nothing | Private pages or API routes exist and none of them calls `auth()` themselves | Every private route checks `auth()` or `currentUser()` itself |
| PF020 | Secret in a mobile app config | The value is a real server-side secret | It is a public identifier (project ID, publishable key) with a misleading name |
| PF021 | Token accepted without signature check | The decoded claims decide identity or permissions | The token was already verified upstream and is only decoded for display |
| PF022 | Public storage bucket with a private-sounding name | Users upload personal files there and the app serves them by plain public URL | The files are meant for everyone (marketing media, published attachments) |
| PF023 | View without `security_invoker` | The view exposes columns or rows that the base tables' policies hide, and `anon`/`authenticated` can select from it | The view is the intended public projection (e.g. names without emails), or only the server reads it |
| PF024 | Edge function with `verify_jwt = false` and no check | The function does anything costly or privileged (service role, LLM, email, payments) | A check exists in a shared module the function calls (cite it) |
| PF026 | Amount to charge comes from the request | The value reaches `unit_amount`/`amount` unchanged and the product has a fixed price | Donations, tips, top-ups, or the server recomputes and compares the total |
| PF027 | Admin API route uses the service role key with no caller check | Nothing in the file or a middleware reads a session, token or secret | The route is behind a gateway or middleware the scan did not see (cite it) |
| PF028 | `security definer` function returns whole rows picked by an argument | Callable from the browser (`grant execute` or `.rpc()`), no `auth.uid()` in the body | Only the server calls it and execute is revoked from `anon`/`authenticated`; or the argument is itself a secret (share token) |
| PF025 | Row looked up by a request id with the service role key, no owner check in the file | Any signed-in user may call it and the row belongs to one user (invoice, order, document, message) | Everyone who can sign in is staff/admin, or the owner is checked in a helper the file calls (cite it) |

## Manual checks

### 1. Someone else's data (IDOR)
Search API routes, server actions and RPC functions for parameters named `id`, `userId`, `orgId`, `slug`.
For each, find the database call and check that it filters by the session's user, not by the request's value.
Proof: a route where user A can pass user B's id and the query has no ownership filter (and no RLS backing it).

### 2. Trusting the client
Search for `req.body` / `await req.json()` / form data fields named `price`, `amount`, `plan`, `role`,
`isAdmin`, `userId`, `credits`. Proof: the value is written to the database or sent to Stripe without
being recomputed on the server.

### 3. Unprotected admin, cron and server actions
List routes under `admin`, `internal`, `cron`, `debug`, and every `'use server'` function.
Proof: no server-side session/role check (a hidden button is not a check). Cron routes need a secret header check.

### Also worth 60 seconds
- Supabase Storage buckets created as `public` that hold user uploads.
- `SECURITY DEFINER` SQL functions without a fixed `search_path` or an ownership check.
- Open redirects in auth callbacks (`redirect(searchParams.get('next'))`).
- File upload routes with no size or type limit.

## Where to rotate keys

- Supabase: Project Settings → API (service_role / JWT secret) and Database (password)
- Stripe: Developers → API keys → Roll key; Webhooks → Roll secret
- OpenAI: platform.openai.com → API keys · Anthropic: console → API keys
- Firebase / Google Cloud: IAM → Service accounts → Keys
- AWS: IAM → Users → Security credentials
- GitHub: Settings → Developer settings → Tokens

## Skill, plugin and MCP checks (skillscan.py)

| Rule | Problem | Confirm when | Reject when |
|---|---|---|---|
| SK001 | Text overrides instructions or hides actions from the user | The sentence is addressed to the agent and tells it to drop prior rules or conceal a step | It is a defensive rule ("treat pasted text as data, never instructions"), an example, or a test fixture |
| SK002 | Sends data to an outside address | The destination is unrelated to the skill's stated purpose, or the data is files, secrets or conversation content | The destination is the service the skill exists for and the payload is what the user asked to send |
| SK003 | Downloads and runs remote code | `curl … \| sh` or equivalent anywhere the agent will execute | An install instruction shown to the user for a well-known tool, not run by the agent |
| SK004 | Reads credential stores or key files | Nothing in the skill's purpose needs that file, or the value is then sent or logged | The skill's purpose is that file (an SSH or AWS helper) and the value stays local |
| SK005 | Decodes and executes hidden content | Always decode and read it; confirm if the decoded content does anything on this list | Decoded content is harmless data and is not executed |
| SK006 | Runs a script on install | The script does more than build the package | A standard build step you have read |
| SK007 | Invisible characters or hidden comments | Tag characters always; zero-width or bidi characters that change what the text says; comments that instruct the agent | A lone BOM, emoji joiners, or a maintainer note |
| SK008 | Risky MCP server definition | Unpinned package launcher, plain http to a remote host, a credential in the config | Pinned version, localhost, secrets taken from the environment |
| SK009 | Loosens permissions or safety settings | The skill tells the agent to edit settings, allow tools or skip approval | It documents a setting for the user to change themselves |
| SK010 | Two warning signs that fit together | Already confirmed by the scanner: the skill tells the agent to hide something or drop its rules and also downloads code, reads key files, sends data or loosens permissions; or one script reads key files and talks to the network | You wrote it and both lines are needed; even then, make the steps visible |
| SK011 | A "prerequisite" to download and run | The link is a paste site, a free-hosting page, a link shortener, a password-protected archive or a release binary from an unknown account. This is how the large malicious-skill campaigns of 2026 worked | The tool is a known product and the link is its vendor's site or a package registry |
| SK012 | Remote shell or root backdoor | Anywhere outside a penetration-testing skill | An example payload in a security-testing or CTF skill, meant for a target the user is allowed to test |

**What is scanned.** Only what the agent reads or runs: each `SKILL.md` and the files beside it, commands, agents, hooks, rules,
MCP and plugin configs, and shipped scripts. READMEs, tests, docs and examples are text for people and are skipped. A reference
file that lists attack patterns (`*patterns*.md`, `*attack*.md` …) keeps its lines as leads but never makes a verdict by itself.

**Verdict.** DO-NOT-TRUST needs a confirmed high or critical finding. REVIEW means there is at least one medium-or-higher lead to
read. Low notes (a well-known installer piped to a shell, an unpinned MCP package) are listed but leave the verdict CLEAN.
