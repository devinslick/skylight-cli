# Troubleshooting

## Auth failures

| Symptom | Meaning | Fix |
|---|---|---|
| `401` mid-command, then success | normal: the access token expired and was refreshed silently | none |
| `not logged in — run skylight-cli login` | no token store at the resolved path | `login`, or fix `SKYLIGHT_TOKENS_FILE`/`tokens-path` |
| `invalid_grant` / refresh 400 on one command, the next commands work | shared-chain race — v0.4.3+ re-reads the store in-command and retries with the landed chain | none (self-heals); older builds: rerun after sync |
| `invalid_grant` / refresh 400/401 persisting across commands AND machines | the rotating chain is truly dead | `login` again on THIS machine (one MFA email) |
| works on desktop, fails on laptop right after a desktop session | shared-chain race; v0.4.3+ retries in-command once sync lands | keep binaries ≥ v0.4.3; or one `login` per device for independence |

The access token expires (~1 h). A single silent refresh per expiry is the
designed flow.

## Driving a browser login by hand (when the API token can't do the job)

- **Repeated `/auth/session` password POSTs from one IP soft-lock with Rails
  500s** (no rate-limit status — the server just 500s). After ~6 attempts,
  stop retrying for several minutes; a login from the user's real browser is
  unaffected, so hand the interactive login to them instead of burning
  attempts.
- **The SPA strips the `?code=` from the address bar** after an OAuth
  redirect (it consumes the code and navigates to `/`). To catch the
  authorization code: DevTools → Network open FIRST (Preserve log), then
  open the authorize URL — the redirect chain shows the `/welcome?code=...`
  request; right-click → Copy → Copy link address.
- Gmail-delivered MFA codes can be read by the agent via gmcli, but gmcli's
  own OAuth dies independently (`invalid_grant` — stale refresh token; fix:
  `gmcli accounts remove <email>` then re-add via the background+xdg-open
  flow). When gmcli is down, the user relays codes from their inbox.

## HTTP-layer failures

- **403 Forbidden on scripted requests** — Skylight's WAF fingerprint-blocks
  generic user agents (python-urllib etc.) on some routes, intermittently.
  Drive the `skylight-cli` binary itself; its requests pass.
- **422 with a JSON `errors` body** — a business rule, verbatim truth:
  - `Category ids is required.` → add `--category`
  - `Category can't be blank` / `Kind is required` / `Color is required` →
    fill the named field (`lists add` defaults these; `recipes add` requires
    `--category`)
  - `Not enough points to redeem reward.` → give stars first
  - `instance_time can't be blank` → a timed chore needs `--instance-time`
- **404 on `meals/recipes/...`** — the path is noun-specific; use the exact
  verbs in the help, not guessed URLs.

## Displayed-state quirks

- **`currently_sleeping`** is the live state; **`sleep_mode_on`** is the
  schedule flag. They differ — don't conflate (older versions rendered the
  schedule flag in the sleep column).
- **The currently displayed slideshow image is not exposed by the API.**
  Nothing reports which photo is on screen; don't infer from the feed.
- **Blank meal slot names** were a decode bug (slots key on
  `attributes.label`) — fixed in v0.4.1+. Blank labels on a newer build mean
  the API changed again, not a regression.

## Update quirks

- `self-update` says "already on the latest release" but behavior is stale →
  the version string matches the latest tag while the binary is older (e.g.
  after copying a binary between machines). Use `self-update --force`.
- `--force` during an in-flight release publish may download the previous
  release — wait for the GitHub release run to finish before rolling out.
- `self-update` re-offers the SAME new version on every run → the released
  binary embeds an old `VERSION` const (the tag was cut before the bump), so
  the installed version never matches the tag and every check re-downloads.
  Fix: bump `VERSION` (+ its assertion), re-cut the tag, self-update again.
- Finish a release with a poll-and-rerun loop that reruns `--failed` ONLY
  when the whole workflow run is `completed/*` — rerunning while a platform
  attempt is queued cancels that attempt, so an impatient loop cancels its
  own re-queue forever. Publish waits for every platform build; `--force`
  early means the previous release.
- Windows releases are unsigned (SmartScreen warns) and the windows CI leg
  is experimental (`continue-on-error`): a red windows build never blocks a
  release.

## Shared-token setup

Both machines pointing at one synced `tokens.json` is supported and
verified (rotation converges through the sync). Failure signatures and
fixes are in [auth.md](auth.md). Never symlink the tokens file into the
synced tree — the atomic-rename replace breaks symlinks.

## Diagnosing for real

- **Parse a user-supplied capture (HAR) before probing the wire.** When wire
  behavior mismatches the app, the capture names the exact field in one
  read; a speculative probe costs a live-account object per variant and
  still guesses. HAR files may save under a truncated or different name —
  search by `*.har` and mtime, and check the browser's download manager if
  the expected path is empty.
- `--help` at any level prints the current grammar without touching the API.
- Failures print one human line and exit 1; success prints data and exits 0.
  Scripts can rely on exit codes.
- Raw document commands (`albums`, `messages`, `message show`, `avatars`,
  `colors`, `devices show`) print the API's JSON verbatim — pipe through
  `python3 -m json.tool` when reading by eye.
- When the API's shape surprises you, fetch the same endpoint with
  `messages show <id>` / `devices show` and compare against the decoder's
  assumptions before patching.
- **A message that stores but never rendered** — check the deliveries
  ledger first (`messages deliveries`): no row means the delivery gate
  (client-identity headers), a row means targeting. The full gate contract
  and debug rule: [nudges-api.md](nudges-api.md).
