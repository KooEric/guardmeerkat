# Guardmeerkat plugin for Claude Code

**Your AI built an app. Is it safe to ship?**

Guardmeerkat is a pre-launch security check for apps built with AI tools. Ask Claude whether
your app is safe to launch, and it scans the project, verifies every lead by reading the code,
and answers with a GO or NO-GO verdict and a short list of confirmed problems with fixes you
can apply today. It looks for leaked keys, Supabase tables without row level security, open
Firebase rules, Stripe webhooks without signature checks, and paths that could run up an LLM
bill.

It can also check whether a skill, plugin or MCP server is safe to install, and it watches the
skills, plugins and MCP settings you already have.

## Before you use it

The plugin needs Claude Code with shell access and Python 3 on your computer. It has no other
dependencies.

Then ask in your own words:

> 이 앱 출시해도 안전해?
> Is this app safe to launch? Check it before I deploy.
> 이 스킬 설치해도 돼?

## What it runs

- The skill has Claude run the bundled Python scanners on the project you point it at, then
  read the code behind each finding before reporting it.
- To check a skill or plugin that is not installed yet, Claude fetches it into a new empty
  folder and scans it there without running anything from it.
- Claude changes your code only when you ask it to apply a fix.
- Two hooks run the bundled watcher when a Claude Code session starts and after a shell
  command. The watcher checks only skills, plugins and MCP settings that are new or changed
  since its last run, and prints a short warning when one looks risky. It is read-only and
  makes no network calls.
- The live check runs only when you ask for it and confirm that you own the app. It sends
  read-only requests to your deployed app and to the Supabase or Firebase project that the app
  already exposes to every visitor, and reports counts and names, never row values or full
  secrets.

## Where data goes

Everything runs on your computer. The scanners and the watcher read files locally and make no
network calls. The watcher stores content hashes of the files it checked in the plugin's data
folder, so it can skip unchanged files next time.

The live check uses the network only against the app address you give it, and fetching a
skill or plugin to check uses it only for the address you name. Scan results go into your conversation with Claude, where your Claude account's data
settings apply. The plugin sends nothing anywhere else.

## Limits

A GO verdict means Guardmeerkat found no verified problem, not that the app is secure. It does
not test logins, payments or anything that needs an account, and it never writes to your app or
your data.
