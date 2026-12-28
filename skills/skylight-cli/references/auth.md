# Authentication & tokens

## Signing in

```shell
skylight-cli login
# prompts: email → password → "Enter the verification code Skylight emailed you"
skylight-cli login --email you@example.com --password-stdin   # scripted form
```

The emailed code is required **once per device**. After login the CLI holds
an access token (~1 hour) and a refresh token (long-lived, single-use
rotating): whenever the access token expires, the next command silently
refreshes it and retries. No further emails.

Sign-in is origin-pinned (requests only go to `app.ourskylight.com`) and the
password POST carries the full Rails form (an authenticity token from the
sign-in page — posting credentials alone is CSRF-rejected and masquerades as
"wrong email or password").

## Where tokens live

Resolution order for the store path:

1. `SKYLIGHT_TOKENS_FILE` env var (non-empty wins)
2. `~/.config/skylight-cli/tokens-path` — a one-line file containing the path
   (useful because non-interactive ssh never sources shell profiles)
3. `$XDG_STATE_HOME/skylight-cli/tokens.json`, else
   `~/.local/state/skylight-cli/tokens.json`

The file is created `0600`. Tokens are never printed — not by `status`, not
in errors. Do not echo them in scripts.

## Sharing one chain across machines (supported design)

Both machines can point at one store inside a synced folder:

```
~/.config/skylight-cli/tokens-path  →  /configs/shared-workstations/skylight-cli/tokens.json
```

Consequences (all verified live):

- The refresh token is **single-use rotating**: every refresh invalidates the
  previous token. Whichever machine refreshes rewrites the shared file; Syncthing
  delivers the rotated chain to the other in ~seconds on a LAN.
- A machine acting on a stale copy hits a transient `invalid_grant`. Since
  v0.4.3 the CLI self-heals inside the failing command: on `invalid_grant` it
  re-reads the store once and retries with the newer chain sync has landed —
  the failure surfaces only if the store still holds the same (dead) token.
  Older builds: wait for sync and rerun the command.
- If both machines refresh between syncs, last writer wins; the loser's
  command retries once against the landed chain and fails only when the
  store still holds the dead token. Wait for sync (seconds on a LAN), rerun,
  no re-login.
- Never symlink the tokens file: every refresh is a temp-file + rename over the
  path, which replaces a symlink with a regular file and silently desyncs.
- The durable alternative is one `login` per device (each holds an independent
  chain; Skylight allows multiple registered clients).

## Self-update

```shell
skylight-cli self-update            # no-op when already on the latest tag
skylight-cli self-update --force    # re-download even when versions match
```

Flow: fetch `releases/latest` from the pinned GitHub API → pick the asset for
the build target → download over bounded pinned-host redirects → verify sha256
against GitHub's per-asset `digest` → replace the PATH-resolved binary via a
mode-preserving write (the exec bit survives).

Timing caveat: during an in-flight release publish, `releases/latest` may
briefly resolve to the previous release — a `--force` update in that window
downloads the older build. Wait for the release run to finish before rolling
out.

## Recovery

- `401`/`invalid_grant` that survives a sync catch-up → the refresh chain is
  dead: run `skylight-cli login` again (one MFA email).
- `status` shows whether tokens exist; it never prints them.
