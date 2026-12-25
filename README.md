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

v0.1.0 scaffolding: origin pin, PKCE (RFC 7636 S256, pinned to the RFC
vector), CLI entry. The sign-in flow, token persistence and the read
commands land next; media upload is out of scope for v1.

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
