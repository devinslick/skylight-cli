# Nudges (text messages) — discovered wire contract, NOT yet implemented

Status: the API contract below is verified against the live account
(net-zero create/read/delete cycles), but the CLI has no `nudges` noun yet.
Implement it as the next domain noun; this file is the spec. The web app
labels the feature "Messages" (URL slug `/calendar/<fid>/nudges`) — do NOT
confuse it with the photo feed: on the wire, photos live at `/messages`
and nudges at `/nudges`, so the CLI keeps `messages` = photo feed and adds
`nudges` as the new noun (nouns stay 1:1 with API resources).

## Wire contract (all verified)

- `GET /api/frames/{fid}/nudges?after=ISO&before=ISO` — windowed list;
  BOTH bounds required (`After is required.` / `Before is required.` 422
  otherwise). Recurring nudges expand into one row per occurrence (same
  parent id, different `deliver_at`) — like calendar event instances, but
  WITHOUT unique instance ids.
- `POST /api/frames/{fid}/nudges` — minimum accepted payload:
  `{"category_ids": [<member-category ids>], "body": "text",
  "deliver_at": "ISO with offset"}` → 200 + the document. Recipients are
  the SAME member category ids stars/rewards use (`--category`).
- Optional create fields: `from` (sender label string), `device_ids`
  ([device ids] = the form's "Show on"; omitted = all devices), `rrule`
  (RRULE string) + `recurring_until` (date) for repeats.
- `voice_kind` defaults to `kirk_voice` (Read Aloud ON). `"voice_kind":
  null` in the payload is a hard 500 — the OFF value is unknown; discover
  it with one create→PATCH→delete cycle before wiring a `--voice` flag.
- `PATCH /api/frames/{fid}/nudges/{id}` — expected but UNVERIFIED (the
  first probe bundle 500'd on `voice_kind: null` before reaching PATCH).
- `DELETE /api/frames/{fid}/nudges/{id}` — 200; deletes the nudge AND all
  recurring instances (no instance-level delete exists).
- Document shape: `{data: {id, type: "nudge", attributes: {id, body,
  deliver_at, rrule, recurring_until, voice_kind, recurring, audio_url},
  relationships: {categories: {data: [{id, type: "category"}]}}}}`.
- `audio_url` exists (voice notes) — the upload endpoint is undiscovered;
  out of v1 scope. Same for the "Need an Idea?" suggestion service.

## Proposed verb set (pending approval → implement)

- `nudges` — verb screen (the read needs a window)
- `nudges list --from D --to D [--raw]` — deliver_at, to-names, body,
  recurring marker; instances expanded per-row
- `nudges send <text> --to <member-ref>[,...] [--at TS] [--from-label S]
  [--devices <ref,...>] [--every daily|weekly|RRULE] [--until D]
  [--voice on|off]` — `--at` omitted delivers now; `--to` REQUIRED (no
  default recipient for family-facing sends)
- `nudges edit <id> [...]`, `nudges show <id>`, `nudges delete <id>`

## Discovery technique (reusable)

- The 422 error body IS the schema: POST `{}` and feed each
  `"X is required."` field back until accepted — nothing is created on 422.
  Bisect optional fields one variant at a time; 500s also create nothing.
- BUT every ACCEPTED probe creates a live object. A bisect over five
  optional fields creates one nudge per accepted variant — purge by LISTING
  and deleting every row carrying a probe marker (`"CLI probe — ignore"`),
  never by the first captured id; capturing one id orphans the rest.
- `null` for an enum-ish optional field (`voice_kind: null`) is a hard 500,
  not a 422 — omit the key entirely when probing.
