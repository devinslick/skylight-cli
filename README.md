# skylight-cli

The [Skylight Calendar](https://www.ourskylight.com/) from your terminal —
sign in with an email and password, answer the email verification challenge,
and read frames, calendar events, lists, chores and rewards.

**Experimental.** Written in [Blood](https://github.com/anomalyco/blood)
(pre-alpha, no stability before 1.0) and riding Blood's TLS stack, which is
unaudited. For personal use only — do not point it at credentials you are not
willing to treat as experimental. The hardened Python client
([devinslick/skylight-api](https://github.com/devinslick/skylight-api)) is the
production-grade sibling; this repo is where the same wire knowledge meets a
new language.

## Status

v0.2.1 — functional for sign-in and reads: `login` (origin-pinned
password sign-in, email verification two-step, PKCE token exchange,
tokens persisted to the XDG state dir), `status`, and `frames`
(authenticated, with an automatic refresh cascade when the access
token expires). Calendar, lists, chores and rewards land next; media
upload is out of scope for v1.

## Usage

```shell
skylight-cli login                 # prompts for email + password (+ emailed code)
skylight-cli login --email you@example.com --password-stdin
skylight-cli status                # whether tokens are stored (never prints them)
skylight-cli frames                # the frames on the account
skylight-cli version
```

Tokens live in `$XDG_STATE_HOME` (or `~/.local/state`)`/skylight-cli/tokens.json`,
created with user-only permissions; `status` never prints them.

## Building

Requires the Blood toolchain (0.0.20 or newer):

```shell
blood test      # inner loop
blood check     # finish gate
blood lint      # finish gate
blood run        # prints usage
```

## License

MIT — see [LICENSE](LICENSE).
