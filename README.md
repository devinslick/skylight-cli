# skylight-cli

The [Skylight Calendar](https://www.ourskylight.com/) from your terminal —
sign in with an email and password, answer the email verification challenge
once, and read and write frames, calendar events, lists, chores, rewards,
meals, recipes and devices.

**Experimental.** Written in [Blood](https://github.com/anomalyco/blood)
(pre-alpha, no stability before 1.0) and riding Blood's TLS stack, which is
unaudited. For personal use only — do not point it at credentials you are not
willing to treat as experimental. The hardened Python client
([devinslick/skylight-api](https://github.com/devinslick/skylight-api)) is the
production-grade sibling; this repo is where the same wire knowledge meets a
new language.

## Status

v0.3.2 — command surface at parity with the Python client across the
non-media domains: calendar (events CRUD for a date range, source
calendars, family members), lists and list items, chores (create, edit,
complete/uncomplete, delete), rewards and star points (balances, adjust,
rewards CRUD, redeem/unredeem), the task box, meals and recipes
(sittings, categories, recipes CRUD, recipe to grocery list), and
devices (get/patch/sleep, alarms) plus the social reads (albums,
messages, avatars, colors). Media upload is out of scope for v1.

A `self-update` command downloads the latest release for your
platform from GitHub, verifies its sha256 against the published
digest, and replaces the installed binary.

Sign-in is a one-time email verification: after `login`, an expiring
access token is renewed automatically from the stored refresh token —
no further prompts or emails. Every request is origin-pinned; tokens
are persisted to the XDG state dir with user-only permissions and are
never printed.

## Usage

```shell
skylight-cli login                 # prompts for email + password (+ emailed code, once)
skylight-cli status                # whether tokens are stored (never prints them)
skylight-cli frames                # the frames on the account

skylight-cli calendar events 5377413 --from 2026-12-20 --to 2027-01-10 --tz America/Chicago
skylight-cli calendar add 5377413 "Dentist" --start 2026-12-27T15:00:00 --end 2026-12-27T16:00:00
skylight-cli lists 5377413         # lists, then: items <lid> / add / edit / rm
skylight-cli chores 5377413 2026-12-01 2027-01-31
skylight-cli points 5377413        # star balance per family member
skylight-cli stars give 5377413 5 --member 20971109
skylight-cli rewards 5377413       # then: reward-add / reward-redeem / ...
skylight-cli taskbox 5377413
skylight-cli meals 5377413 2026-12-20 2027-01-10
skylight-cli recipes 5377413       # then: recipe-create --category <id> / recipe-to-list
skylight-cli devices 5377413       # then: device / sleep / alarms / alarm
skylight-cli version
```

`skylight-cli` with no arguments prints the full grouped command list;
every command prints a one-line usage hint when its arguments are
missing or malformed. The frame id is the number `frames` prints.

Tokens live in `$XDG_STATE_HOME` (or `~/.local/state`)`/skylight-cli/tokens.json`,
created with user-only permissions; `status` never prints them. Set
`SKYLIGHT_TOKENS_FILE` to keep the store somewhere else — a Syncthing-shared
path, for example, so several machines share one rotating token chain.

## Building

Requires the Blood toolchain (0.0.20 or newer):

```shell
blood test      # inner loop
blood check     # finish gate
blood lint      # finish gate
blood run       # prints usage
```

Releases are cut by pushing a `v*` tag; CI builds linux-x64,
macos-arm64 and windows-x64 binaries plus SHA256 checksums.

## License

MIT — see [LICENSE](LICENSE).
