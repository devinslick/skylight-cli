# skylight-cli

The [Skylight Calendar](https://www.ourskylight.com/) from your terminal —
sign in once (email + password + an emailed code), then read and write
calendar events, lists, chores, star points, rewards, the task box, meals,
recipes and device settings. Tokens renew silently; no further emails.

**Experimental.** Written in [Blood](https://github.com/anomalyco/blood)
(pre-alpha, no stability before 1.0) and riding Blood's TLS stack, which is
unaudited. For personal use only — do not point it at credentials you are not
willing to treat as experimental. The hardened Python client
([skylight-community/skylight-api](https://github.com/skylight-community/skylight-api)) is the
production-grade sibling; this repo is where the same wire knowledge meets a
new language.

## The Skylight clients

Three clients of one wire. Its contract — an OpenAPI spec with per-operation
provenance, per-domain digests and a conformance matrix across all three —
lives with the Python SDK, and the other two are checked against it.

| Repo | What it is | Status |
|---|---|---|
| [skylight-community/skylight-api](https://github.com/skylight-community/skylight-api) | The Python SDK (`pip install skylight_api`): aiohttp-native, typed, refuses locally where the wire fails silently — and the wire spec itself. | Beta, 0.x |
| [skylight-community/skylight_calendar](https://github.com/skylight-community/skylight_calendar) | The Home Assistant integration (HACS): calendar events, chores, meals, lists, stars, Task Box, device settings and photo upload as entities and actions. | Maintained, 3.x |
| **[skylight-community/skylight-cli](https://github.com/skylight-community/skylight-cli)** | The terminal client, written in Blood: a noun-verb surface at parity with the SDK, names instead of ids, tokens that renew silently, an agent skill embedded in the binary. | Pre-alpha, personal use |

## Status

v0.5.7 — the CLI surface is a noun-verb hierarchy at parity with the Python
SDK across the non-media domains (calendar events CRUD, lists and items,
chores with completions, star points and rewards, the task box, meals and
recipes, device settings and alarms), plus Messages — text to the frame's
screens, sent with the delivery gate the SDK also sends — image downloads
(`photos download`, `avatars download`) and a verified self-updater. Media
upload is out of scope for v1.

## Installing & updating

Grab the binary for your platform from
[Releases](https://github.com/skylight-community/skylight-cli/releases)
(linux-x64, macos-arm64, windows-x64 — each with a sha256 sidecar), or let
the CLI do it:

```shell
skylight-cli self-update          # download latest + verify sha256 + replace
skylight-cli self-update --force  # re-download even when versions match
```

The download is verified against the sha256 digest GitHub publishes with
each release before anything is replaced.

## Usage

Sign in once — the emailed code is per device:

```shell
skylight-cli login
```

Then everything hangs off domain nouns. **No frame id needed**: the CLI
finds your frame(s) automatically; `--frame <id-or-name>` overrides.

```shell
skylight-cli status                            # whether tokens are stored
skylight-cli frames                            # the frames on the account

skylight-cli calendar events --from 2026-12-20 --to 2027-01-10 --tz America/Chicago
skylight-cli calendar add "Dentist" --start 2026-12-27T15:00:00 --end 2026-12-27T16:00:00
skylight-cli calendar edit <event-ref> --summary "Dentist (moved)"
skylight-cli calendar delete <event-ref>
skylight-cli calendar members                  # family members (assignment targets)
skylight-cli calendar sources                  # connected calendars

skylight-cli lists                             # the lists
skylight-cli lists items grocery               # name fragments resolve — no ids to memorize
skylight-cli lists add --label "Hardware store"
skylight-cli lists items grocery add --label "2x4 studs"
skylight-cli lists items grocery edit-item 240078369 --done true

skylight-cli chores list --from 2026-12-01 --to 2027-01-31
skylight-cli chores add "Trash" --start 2026-12-27 --category 20971109
skylight-cli chores done <chore-id> --on 2026-12-27      # awards stars
skylight-cli points                            # star balance per family member
skylight-cli stars give 5 --member tabi        # name fragments work for members too

skylight-cli rewards                           # the reward shop
skylight-cli rewards add "Movie night" --points 20 --category 20971109
skylight-cli rewards redeem <reward-id> --category 20971109
skylight-cli taskbox                           # task box items

skylight-cli meals --from 2026-11-01 --to 2026-11-02
skylight-cli meals sit 2026-11-03 dinner --recipe 65284310
skylight-cli recipes                           # the recipe box
skylight-cli recipes to-list <recipe-id>       # ingredients → grocery list

skylight-cli devices                           # the frames' devices
skylight-cli devices set <id> --brightness 80
skylight-cli devices sleep <id> off
skylight-cli albums                            # photo albums (raw JSON)
skylight-cli photos                            # the photo feed (raw JSON)
skylight-cli photos download <message-id>      # fetch a photo's full-size image
skylight-cli avatars download raccoon          # fetch an avatar image

skylight-cli messages list --from 2026-12-01 --to 2027-01-31
skylight-cli messages send "Dinner in 10" --to tabi          # shows on the screens, read aloud
skylight-cli messages send "Chores time" --to tabi --at 2026-12-29T17:00:00
skylight-cli messages send "Bedtime" --to logan --at 2026-12-29T19:30:00 --every daily --until 2027-01-31
skylight-cli messages edit <message-id> --body "New text" --voice off
skylight-cli messages delete <message-id>

skylight-cli version
skylight-cli self-update
```

Help is progressive — every level knows what comes next:

- bare `skylight-cli` prints the nouns
- `skylight-cli <noun>` prints that domain's verbs
- `<noun> <verb>` with missing args prints that verb's synopsis
- `--help`/`-h` at any depth does the same
- `skylight-cli help` prints the full listing
- unknown commands get a did-you-mean suggestion and exit non-zero

## Tokens & multiple machines

Tokens live at `$XDG_STATE_HOME` (or `~/.local/state`)
`/skylight-cli/tokens.json`, created `0600`, never printed. The access
token expires (~hourly) and is renewed silently from the rotating refresh
token — sign in once per device.

Two machines can also **share one token store** through a synced folder:

```shell
mkdir -p ~/.config/skylight-cli
echo '/configs/shared-workstations/skylight-cli/tokens.json' \
  > ~/.config/skylight-cli/tokens-path
```

(with `SKYLIGHT_TOKENS_FILE` as the env-var equivalent). A refresh on one
machine rewrites the shared file; sync delivers the rotated chain to the
other, so stale copies self-heal. Worst case after a collision is one
`login` on the machine that lost the race.

## For agents

An agent-facing skill lives in this repo:
**[skills/skylight-cli/SKILL.md](skills/skylight-cli/SKILL.md)** — it covers
authentication and token handling, every read and write command with
verified live examples, name-resolution rules, live-testing discipline
(net-zero cycles), and the troubleshooting playbook (WAF behavior, business
rule errors, update timing). Point agents at that skill before scripted use.

## Building from source

Requires the Blood toolchain (0.0.23 or newer):

```shell
blood test      # inner loop
blood check     # finish gate
blood lint      # finish gate
blood build --emit exe --target linux-x64 -o skylight-cli
```

Releases are cut by pushing a `v*` tag; CI builds linux-x64, macos-arm64
and windows-x64 binaries plus SHA256 checksums. The publish step is
retry-safe (re-uploads on re-runs); the windows leg is experimental and
never blocks a release.

## License

MIT — see [LICENSE](LICENSE).
