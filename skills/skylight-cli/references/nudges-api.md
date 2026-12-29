# Messages (nudges) — implemented wire contract

Status: shipped as the `messages` noun (v0.5.0+, user-facing naming per
Devin — CLI nouns follow Skylight's app labels, not wire slugs; the photo
feed moved to `photos`). Create/read/edit/delete all work against the live
account, and **delivery is solved**: messages render on the frame with
audio, verified through the deliveries ledger (2026-12-28, skylight-cli
0.5.6+).

## Wire contract (all verified live)

- `GET /api/frames/{fid}/nudges?after=ISO&before=ISO` — windowed list, both
  bounds required (422 `After is required.` otherwise). Recurring series
  expand to per-occurrence rows sharing the parent id (no unique instance
  ids). The server expands past `recurring_until` to the window end — the
  list shows the window, not the series end.
- `POST /api/frames/{fid}/nudges` — minimum:
  `{category_ids: [...], body, deliver_at}` → 200 + single-object `data`
  echo (the LIST doc wraps an array — decode create/edit echoes with a
  single-object doc).
- Recipients: category ids. BOTH kinds bind the UI's Send To checkbox
  (verified) — the CLI resolves the named profile rows (label carries no
  email address), matching the app's people picker.
- `from` (label string), `device_ids` ([ids]), `rrule` + `recurring_until`,
  `sender_category_id` (profile category id = the From binding) all accepted
  on create (200). `voice_kind`: `kirk_voice` (default, Read Aloud ON),
  `parent_voice`, `silent` (= OFF; `null`/`"none"`/`"off"` are hard 500s).
- The app's own zod schema (mined from its JS bundle) carries
  `all_profiles: bool` and `all_devices: bool` on create — the UI's "Show
  on: All devices" default.
- `PATCH .../nudges/{id}` — verified (body, voice_kind, rrule:null clears a
  series, device_ids accepted). `DELETE` — removes the nudge and every
  recurring instance.
- Naive `deliver_at` (no offset) stores as UTC — pass `Z`/offset-aware or
  you schedule in the past.
- `audio_url` is SERVER-SYNTHESIZED TTS for read-aloud nudges (populated
  after create — no client upload). Voice-note upload + "Need an Idea?" are
  still undiscovered.

## The delivery gate (settled 2026-12-28)

A message renders only when the request carries the **client-identity
headers** the web app sends — this is the whole gate:

```
User-Agent: SkylightMobile (web)
Skylight-Api-Version: 2026-12-14
Origin: https://ourskylight.com
Referer: https://ourskylight.com/
```

Byte-identical creates delivered on time WITH these headers (immediate,
person-targeted and scheduled) and sat unrendered — accepted 200, listed,
zero ledger rows — WITHOUT them. The default client identity for every
other route stays the spec's `2026-05-01` stamp under a browser-grade UA;
only the `/nudge*` routes carry the gate (skylight-cli api.blood routes on
`/nudge` in the URL).

The payload shape is its own silent-drop contract (each verified by probe):

- `device_ids` must be an array of **strings** — numeric ids are dropped
  server-side (200, no `devices` relationship, never renders).
- `all_devices` / `all_profiles` booleans are ALWAYS present (even
  `false`); hybrid shapes with missing booleans never render.
- `sender_category_id` is always carried (`null` when unset).
- `voice_kind` is `kirk_voice | parent_voice | silent` — anything else,
  including null, is HTTP 500.

Debug rule: a created message that never rendered → check the
deliveries ledger first. No row = the delivery gate (the headers). A row =
look at the `devices`/`recipient_category_ids` targeting.

## Discovery technique (reusable)

- The 422 error body IS the schema: POST `{}` and feed each
  `"X is required."` field back until accepted — nothing is created on 422,
  and 500s also create nothing. But every ACCEPTED probe creates a live
  object: purge by LISTING and deleting every row with the probe marker,
  never by the first captured id.
- The web app is an Expo SPA — its JS bundles carry the full zod request
  schemas. GET the welcome page, take the `index-*.js` bundle, and grep for
  the resource name (`nudge`) — the schema objects list every accepted field
  including ones the wire silently ignores (`all_devices`), the enum values
  (`kirk_voice`/`parent_voice`/`silent`), and the response shapes. Lazy
  route chunks live under `/_expo/static/js/web/` listed in a `"paths"` map
  inside the main bundle.
- The deliveries ledger (`GET /nudge_deliveries`) is the render-event log —
  check it (not the screen) to test whether any create actually delivered.
