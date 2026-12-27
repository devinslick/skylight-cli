---
name: skylight-cli
description: Drive the Skylight Calendar from the terminal with skylight-cli — authentication, reading and writing calendar events, lists, chores, rewards, meals, recipes and devices. Use when a task runs, scripts, debugs or extends the skylight-cli binary, or manages its token store.
---

# skylight-cli

A terminal client for the [Skylight Calendar](https://www.ourskylight.com/):
sign in once (email + password + an emailed code), then read and write
calendar events, lists, chores, star points, rewards, the task box, meals,
recipes and device settings. Everything else is progressive disclosure —
read the reference that matches the task:

| Task | Read |
|---|---|
| Signing in, tokens, shared-token setups, self-update | [references/auth.md](references/auth.md) |
| Reading data (any `get`/listing command, name resolution, pagination) | [references/reading.md](references/reading.md) |
| Writing data (create/edit/delete, live-testing discipline) | [references/writing.md](references/writing.md) |
| Something fails or behaves oddly | [references/troubleshooting.md](references/troubleshooting.md) |

## The binary is self-documenting

An agent that only has the release binary can read this skill from the
binary itself: `skylight-cli skill` prints this document; `skylight-cli
skill auth|reading|writing|troubleshooting` prints the matching reference;
`skylight-cli skill --all` prints everything. The embedded text is
generated from these files (tools/gen_skill_text.py) and a drift test
keeps them in sync.

## Quickstart

```shell
skylight-cli login          # once: email, password, emailed code
skylight-cli frames         # the frames on the account
skylight-cli chores list --from 2026-12-01 --to 2027-01-31
skylight-cli self-update    # later: fetch + verify + install the latest release
```

## The shape of the CLI

Nouns own domains; verbs are consistent across nouns:

| Noun | Bare noun lists | Verbs |
|---|---|---|
| `calendar` | noun help | `events` `add` `edit` `delete` `members` `sources` |
| `lists` | the lists | `items` `add` `edit` `delete` `add-item` `edit-item` `delete-item` |
| `chores` | noun help | `list` `add` `edit` `done` `undone` `delete` |
| `points` | balances | — |
| `stars` | noun help | `give` `take` |
| `rewards` | the shop | `add` `edit` `delete` `redeem` `unredeem` |
| `taskbox` | items | `add` |
| `meals` | noun help | `categories` `sit` (the page read takes `--from/--to`) |
| `recipes` | the box | `show` `add` `edit` `delete` `to-list` |
| `devices` | the frames | `show` `set` `sleep` `alarms` `alarm` |
| `albums` `messages` `avatars` `colors` | raw documents | `messages show/delete/download` · `avatars download` |

Help is progressive: bare run prints the nouns; `<noun>` prints that
domain's verbs; `<noun> <verb>` (or missing args) prints that verb's
synopsis; `--help`/`-h` is intercepted at every level; `help` prints the
full wall. Unknown verbs get a did-you-mean suggestion. Every command
exits `0` on success and `1` on failure.

## Conventions that matter

- **No frame ids.** Commands default to the account's single frame;
  `--frame <id-or-name-fragment>` overrides (fragments resolve
  case-insensitively against frame names).
- **No id memorization.** Label-bearing references accept raw ids or
  case-insensitive name fragments (`lists items grocery` → the Grocery
  List). Ambiguous fragments print candidates and exit 1; chores are the
  exception (raw occurrence ids — see [references/reading.md](references/reading.md)).
- **Range reads use `--from/--to`** (ISO dates); calendar times render UTC
  unless `--tz` is given.
- **Tokens are secrets.** They live `0600` in the token store and are never
  printed — not by `status`, not in errors, not by you.

## Hard-won gotchas

- `recipes add` requires `--category` (the live API refuses categoryless
  recipes); `chores add` and `rewards add` fan out per family member and
  need at least one `--category`.
- `messages download` and the feed walk need the module's default page
  token; an empty page token serves a different page.
- The binary passes Skylight's WAF; ad-hoc scripts with generic user
  agents may get 403 on some routes — prefer driving the binary.

Details in the references. When something misbehaves, check
[references/troubleshooting.md](references/troubleshooting.md) before
assuming a bug.
