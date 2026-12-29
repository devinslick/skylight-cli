# Spec audit — skylight-cli vs skylight-api (2026-12-29)

Audit of `/repos/skylight-cli` against the source-of-truth spec in
`/repos/skylight-api` (`openapi.yaml` + digests), per the brief in
`~/Work/skylight-cli-audit-brief.md`. Base: skylight-cli v0.5.6 (ff886ba).
Every wire claim below was settled by a live probe on 2026-12-28 or
2026-12-29 unless the row says otherwise; all probes ran net-zero
(PROBE-labelled artifacts, deleted before the sweep, read-backs recorded).

Method: reads first; writes as labelled probes with a re-GET after each
update (a 200 proves acceptance, never effect); the deliveries ledger used
as the render witness for Messages. Spec facts discovered here went back
into the spec first (PR `settle-the-three-patch-disputes` in skylight-api),
then the CLI was corrected to match — the spec leads.

## Verdicts by operation (spec status before → after)

| Operation | Before | After | CLI behaviour | Verdict / probe |
|---|---|---|---|---|
| `updateCalendarEventPatch` PATCH /calendar_events/{id} | disputed | **verified-live 2026-12-28** | PATCH (calendar.blood) | PATCH {summary} on a created event → 200, patched echo, window re-GET carries it (after the ~15 s listing-index settle); PUT control on the same id matched. **CLI keeps PATCH — no PUT helper needed.** |
| `updateListPatch` PATCH /lists/{id} | disputed | **verified-live 2026-12-28** | PATCH (lists.blood) | PATCH {label} renames a created list; detail re-GET carries it. |
| `updateListItemPatch` PATCH /lists/{id}/list_items/{id} | disputed | **verified-live 2026-12-28** | PATCH (lists.blood) | PATCH {label} renames; PATCH {status: completed} ticks and {status: pending} reopens. Control: {completed: true} ignored through BOTH verbs. The dropped tick was the body key, not the verb. |
| `updateListItem` PUT …/list_items/{id} | verified-live | verified-live | not sent (CLI PATCHes) | PUT {status} tick/reopen confirmed as the integration's shape (probe). |
| `getDevice` GET /devices/{id} | verified-live 2026-12-26 | unchanged | ✓ devices.blood | Conformance mark recorded (already ✓ in the regenerated matrix). |
| `listMessageDeliveries` GET /nudge_deliveries | verified-live | + **62-day window cap** (422, 2026-12-29) | — → **✓ new `messages deliveries` verb** | Implemented (main.blood/messages.blood); default window inside the cap; `--raw` supported. |
| Messages render claim (SKILL.md, nudges-api.md) | "API-created nudges never render — open question" | **settled**: the gate is client identity | api.blood routes /nudge* to the gate | Byte-identical A/B: SkylightMobile UA + `Skylight-Api-Version: 2026-12-14` (+ Origin/Referer) → on-time delivery + render; CLI's own UA → 200, listed, never renders. Docs corrected; skill_text regenerated. |
| Message default client identity | api.blood stamped 2026-12-14 globally (wrong) | default = browser-grade UA + `2026-05-01` (spec); gate on /nudge* only | api.blood execute() | Route-based dispatch on the URL; frames/lists/points smoke-tested under the default identity. |
| `deleteTaskBoxItem` DELETE /task_box/items/{id} | captured | **verified-live 2026-12-29** | — → **✓ new `taskbox delete`** | 204 on a created item. Closes the orphan problem (`taskbox add` had no cleanup). |
| `updateTaskBoxItem` PUT /task_box/items/{id} | captured | **verified-live 2026-12-29** | — → **✓ new `taskbox edit`** | 200. **Found a real defect:** the CLI's `taskbox add` sent a JSON:API envelope the wire refuses 422 ("Summary can't be blank") — `taskbox add` had never worked live. Body is FLAT; the stars key is `reward_points` (a `points` key is silently ignored). Fixed + live-proofed: create → edit → delete → sweep 0. |
| `updateMealSitting` PUT /meals/sittings/{id}/instances/{date} | captured | **verified-live 2026-12-29** | not implemented | 200 against a probe-created sitting. Out of scope for the CLI for now (no sit-edit verb); the route + body are settled in the spec for whoever builds it. |
| `deleteMealSitting` DELETE …/instances/{date} | captured | **verified-live 2026-12-29** | not implemented | 200; the row left the window read. Same reasoning as above — recorded, not shipped. |
| `createMealSitting` body | "omit meal_recipe_id to block the slot" | **contradicted** (422 `meal_recipe can't be blank`; `summary` refused `must be blank`) | meals sit sends date+category+recipe ✓ correct | Spec note corrected with both live refusals. |
| `updateMealCategory` PATCH /meals/categories/{id} | captured | captured (unprobed) | not implemented | Out of scope: no CLI surface, no client sends it. Recorded. |
| `getFrame` GET /frames/{id} | verified-live | unchanged | not implemented | Out of scope: listFrames covers the CLI's frame resolution. |
| `getPlusAccess` | verified-live | unchanged | not implemented | Deliberate (per the brief). |
| `updateCalendarEvent` / `updateList` / `updateListItem` (the PUTs) | verified-live | unchanged | not sent | Covered by the CLI's verified PATCH equivalents; no PUT helper added. |
| OAuth/sign-in routes | — | — | signin.blood | Covered by the inventory override (per the brief); not re-probed. |

## New wire facts recorded into the spec

1. PATCH is accepted and applied on calendar events, lists and list items
   (three disputed rows → verified-live).
2. `completed: true` on a list item is dropped through PUT **and** PATCH;
   the completion key is `status` (list_items spell `completed` as a state,
   not a bool key).
3. The calendar listing index settles ~10-15 s after a create — a re-GET
   without a pause reads as a silent failure (trap added to calendar.md).
4. The nudge_deliveries window cap is 62 days (422 with the exact message).
5. The Task Box create is flat (the modelled envelope is refused 422) and
   its stars key is `reward_points`.
6. The meal-sitting create requires `meal_recipe_id` (the captured
   block-the-slot shape did not reproduce) and refuses `summary`.
7. The Task Box update/delete routes are real (PUT 200 / DELETE **204**).

## CLI fixes shipped (this repo)

- `4b6deb4` lists: the completion key is status, not completed (reads
  parse `attributes.status`; writes send {label, status}; live tick/reopen
  proof).
- `d3489cc` messages: per-route delivery gate + the `messages deliveries`
  verb; the 62-day default window; skill docs state the settled contract;
  synthetic fixtures.
- `7b6ece2` taskbox: flat create body + `taskbox edit`/`taskbox delete`
  verbs; api.blood gains put_json.
- Tests: 146/146 green (`blood check`/`blood lint` clean; skill_text drift
  gate in sync).

## Not done / deliberately out of scope

- The web-app HAR capture of an item tick (the API probes already settle
  the body; record the HAR if one comes to hand).
- Meal-sitting edit/delete CLI verbs (routes settled, no verb yet).
- `updateMealCategory`, `getFrame`, `getPlusAccess`, the photo-upload flow
  (`getCloudUploadCredentials`/`notifyMediaUpload`) — no CLI surface;
  recorded here as the decision of record.
- A scheduled-message render test needs a person watching the frame —
  deferred to Devin's end-to-end pass (the immediate + ledger proofs stand).
