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
| `calendar` | noun help | `events` `add` `edit` `delete` `members` `sources` `countdowns` `search` `accounts` `member-add/edit/delete/show` |
| `lists` | the lists | `items` `add` `edit` `delete` `add-item` `edit-item` `delete-item` |
| `chores` | noun help | `list` `add` `edit` `done` `undone` `delete` `search` `all` `move` |
| `points` | balances | — |
| `stars` | noun help | `give` `take` |
| `rewards` | the shop | `add` `edit` `delete` `redeem` `unredeem` `show` |
| `taskbox` | items | `add` `edit` `delete` |
| `meals` | noun help | `categories` `sit` (`--recipe` required) `unsit <sitting-id> <date> --yes` `sit-edit` (the page read takes `--from/--to`) |
| `recipes` | the box | `show` `add` `edit` `delete` `to-list` |
| `messages` | the list's `--from/--to` synopsis | `list` `send` `edit` `show` `delete` `deliveries` — text to the frame screens (Skylight's "Messages"/nudges): `send <text> --to <member> [--at TS] [--every daily|RRULE] [--voice on|off] [--devices refs] [--from-label S]`; `deliveries` reads the render ledger |
| `devices` | the frames | `show` `set` `sleep` `alarms` `alarm` `config` |
| `albums` `photos` `avatars` `colors` | raw documents | `photos show/ids/caption/delete/download/upload/comments/comment/comment-delete/likes/like/unlike` · `albums create/rename/delete/add/remove` · `avatars download` |
| `notifications` | noun help | `events` `tasks` `messages` (each shows; `set --json` writes) |
| `household` | the config | `set --json` |
| `account` | the user doc | `reminders` (`--interval-weeks N`) |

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
- **Nouns follow Skylight's user-facing labels**, not wire slugs: the app
calls text messages "Messages" (wire: `/nudges`) and the photo stream
"Photos" (wire: `/messages`) — the CLI matches the labels. When adding a
noun, also touch every hardcoded list: `is_noun` (missing it silently
routes the noun to the banner), `noun_verb_words`, the dispatch chain,
`verb_synopsis`, the help wall, and the banner's top-level words. A RENAME
or a split (one noun becoming two) sweeps the same lists plus the help
wall's section headings and the tests that encode the noun list and its
count — a noun screen can read right while the banner and the wall still
describe the old resource.
- **Range reads use `--from/--to`** (ISO dates); calendar times render UTC
  unless `--tz` is given.
- **Tokens are secrets.** They live `0600` in the token store and are never
  printed — not by `status`, not in errors, not by you.

## Where the wire's truth lives

The wire's source of truth is the OpenAPI spec in
[skylight-community/skylight-openapi](https://github.com/skylight-community/skylight-openapi)
(rendered at
[skylight-community.github.io/skylight-openapi](https://skylight-community.github.io/skylight-openapi/);
`openapi.yaml` at the repo root, every operation marked verified-live /
captured / disputed / inferred, with per-domain digests in `docs/` and a
conformance matrix across the clients). The references below are the CLI's
operating notes — how to
drive the binary, what bit us. When a note and the spec disagree, the spec
wins: settle the fact with a live probe, record it in the spec first, then
correct the CLI. `docs/spec-audit.md` is the worked example — the 2026-12-29
audit settled three PATCH disputes, found the `taskbox add` defect, and
proved the Messages delivery gate that way.

## Hard-won gotchas

- `recipes add` requires `--category` (the live API refuses categoryless
  recipes); `chores add` and `rewards add` fan out per family member and
  need at least one `--category`.
- `photos download` and the feed walk need the module's default page
  token; an empty page token serves a different page.
- `taskbox add` sends a FLAT body (`{summary, reward_points, ...}`) — the JSON:API envelope is refused 422, and the stars key is `reward_points` (a `points` key is silently ignored). `taskbox edit`/`delete` close the orphan problem.
- `lists edit-item` sends `{label, status}` — the wire's completion key is
  `status` (`"completed"`/`"pending"`); a `completed: true` bool is silently
  ignored through both PUT and PATCH (wire-verified).
- `messages delete` on a recurring message removes the whole series; the
  listing expands series into per-occurrence rows sharing the parent id.
  `messages deliveries` reads the render ledger — its window caps at 62
  days (422 otherwise).
- `messages send --to` takes people fragments ("tabi"); recipients are the
  named profile categories the UI's Send To checkboxes bind to.
  `--voice off` maps to the wire value `silent` (`null` is rejected with a
  500).
- **Delivery is solved (2026-12-28): messages render with audio** — the
  gate is the client-identity headers (`SkylightMobile (web)` UA +
  `Skylight-Api-Version: 2026-12-14` + Origin/Referer) on the `/nudge*`
  routes, and the payload contract: string `device_ids`, always-present
  `all_devices`/`all_profiles`, `sender_category_id` carried. The CLI sends
  all of this; other clients must too. Debug: `messages deliveries` is the
  render ledger — no row for a sent message means the gate, a row means
  targeting. Full contract: the spec's `docs/messages.md` digest in
  skylight-openapi
  (see "Where the wire's truth lives"), with the probing notes in
  [references/nudges-api.md](references/nudges-api.md).
- Naive `--at` timestamps store as UTC; pass `Z`/offset-aware times. Send-now
  stamps now+2s so the frame's poll cursor cannot skip it.
- **Builds are local** (`blood build` / `blood test` / `blood lint`) — the
  runners run only for FINAL verification (the tagged release). Don't push
  WIP states to trigger runner builds. Keep GitHub Actions on
  Node-24-targeting majors (checkout@v7, cache@v6, upload-artifact@v7,
  download-artifact@v8 — bump when the runner warns again).
- **Release policy: no tag or release until the feature work is COMPLETE.**
  Releases are milestones, not checkpoints — cutting a tag mid-stream was
  rejected and rolled back. The next release carries REAL release notes
  (per-feature, never the placeholder disclaimer) and the plain `vX.Y.Z`
  tag name. Deleting a premature release + tag (`gh release delete vX --yes`
  + `git push origin :refs/tags/vX` + `git tag -d`) restores the state; the
  commits stay and fold into the eventual release. The release-cadence rule
  lives in the repo's `docs/coverage-plan.md` — keep it in sync there too.
- The photo upload is a three-step pipeline (credentials → SigV4-signed
  PUT → notify): credentials are validated STRICTLY before signing (a
  bracketed bucket or empty prefix refuses — a tampered response must not
  steer the signed PUT), the bucket policy requires signing
  `amz-sdk-invocation-id`, `amz-sdk-request`, `if-none-match (*)` and
  `x-amz-user-agent` alongside the standard SigV4 headers, and a photo is
  addressable (show/delete) only once processing finishes.
- Settings bodies (`notifications`, `household`, `devices config`) are
  server-evolving objects: the set verbs pass the caller's JSON through
  verbatim — read first, resend the same shape with changes. The message
  settings carry `nudge_reaction` as a NESTED object (a flat scalar
  answers 422). No-op probes (PUT the exact current values back) settle
  these routes without touching what the family sees.
- The binary passes Skylight's WAF; ad-hoc scripts with generic user
  agents may get 403 on some routes — prefer driving the binary.

Details in the references. When something misbehaves, check
[references/troubleshooting.md](references/troubleshooting.md) before
assuming a bug.

## Iterating on behavior

`blood` is not on PATH: it lives at `~/.blood/toolchains/<version>/blood`
(the version `package.blood` pins) — prepend that directory. For a help- or
docs-only change, verify with `blood check`, `blood lint`, `blood test` in
CI's order and a build to a scratch path (`blood build -o
<scratch>/skylight-cli-dev`) read back with `<build>`, `<build> help` and
`<build> skill` — the installed binary stays the release until self-update.

For iterative live testing, build locally and skip the release cycle:
`blood build -o ~/.local/bin/skylight-cli` takes seconds and the very next
command runs the new binary. Probe on the real account, iterate until the
behavior is verified — cut a release only for proven fixes (the laptop then
syncs via self-update, which is the one thing a local build cannot do).
Tagging an unverified guess burns a version and ships a maybe-bug to the
release channel. Release bodies carry REAL notes (what shipped, per
feature — never the placeholder disclaimer; put the notes in the tag
annotation and `gh release edit vX.Y.Z --notes` after the workflow
publishes).

A release-finisher (the background poll that watches the tagged run,
reruns failed macos jobs, verifies the assets) lives in scratch, which
prunes idle files daily — a session spanning a day loses it. It is cheap
to re-derive from the pattern (poll `gh run view <RUN>` every 120 s, rerun
`--failed` only when the whole run is completed, complete when
SHA256SUMS.txt + all three platform binaries are published); regenerate it
rather than expecting it to survive.

## Maintaining the repo

The skill markdown in this directory is the source of truth for the
embedded `skill` text: after editing any file here, run
`python3 tools/gen_skill_text.py` and commit both together — CI regenerates
and fails on drift. Verify a published release with
`python3 scripts/verify_release_assets.py vX.Y.Z` (header magic + the
GitHub `digest` + the published `.sha256` sidecar, per asset). Contracts discovered live go into
the spec first (see "Where the wire's truth lives"); routes the CLI
deliberately leaves unimplemented are listed in `docs/spec-audit.md`, and
the plan for reaching full wire coverage is `docs/coverage-plan.md`.
[references/nudges-api.md](references/nudges-api.md) keeps the Messages
probing notes.
