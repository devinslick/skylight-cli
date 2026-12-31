# Full feature coverage plan — skylight-cli vs the spec (2026-12-30)

Target: cover every user-reachable operation in the skylight-api contract
(142 operations as of the pyskylight sync) with a CLI verb, in waves that
each ship green (implementation + tests + skill text + a release).

## Where we are

- CLI covers **63 of 142 rows** (44%). Of the 79 uncovered rows, 6 are
  verb-alternative duplicates of covered features (the PUT/PATCH pairs on
  events, lists, items, device settings, task box items) — so the real gap
  is **~73 distinct features**.
- Readiness of the gap (spec status): 26 verified-live (implement directly),
  47 captured/inferred (probe → promote → implement), 6 verb-duplicates
  (no work).

## Rules every wave follows

1. **Spec leads**: a captured/inferred op is probed live first (PROBE-labelled,
   net-zero), the spec row is promoted with its dated probe, and only then is
   the verb implemented. A probe that contradicts the spec updates the spec
   first — never the code.
2. **User-facing naming**: verbs follow Skylight's app labels (Messages =
   `/nudges`, Photos = `/messages`), not wire slugs.
3. **Family-visible writes are batched** for Devin before each wave's
   render-dependent proofs; net-zero everywhere else.
4. Every wave ends with: gates green, skill_text regenerated, conformance
   matrix regenerated, a release, both hosts rolled.

## Wave 1 — reads and settled writes (all verified-live; ~1 release)

Highest value per line of Blood; no probes needed.

| Domain | New verbs | Wire ops |
|---|---|---|
| calendar | `calendar countdowns`, `calendar search <q>`, `calendar accounts` | listCountdowns, searchCalendarEvents, listCalendarAccounts |
| lists | switch the items fetch to the direct route | listListItems |
| meals | `meals unsit <date> <slot>`, `meals sit-edit` | deleteMealSitting, updateMealSitting (both verified-live in the audit) |
| rewards | `rewards show <ref>` | getReward |
| frames | `frames show [ref]`, `frames rename <name>` | getFrame, renameFrame |
| photos | `photos ids`, `photos caption <id> <text>` | listPhotoIds, updatePhotoCaption (PUT captured → probe once first) |

## Wave 2 — authoring: chores, family, albums (~1-2 releases)

Verified-live ops implement directly; captured ones get one probe each.

| Domain | New verbs | Wire ops |
|---|---|---|
| chores | `chores add` (flat, single member), `chores search`, `chores all`, `chores move`, `chores bulk-delete` | createChore, searchChores, listAllChores, moveChore, bulkDeleteChores* |
| family | `family add`, `family edit`, `family delete`, `family show`, `frame users` | createCategory, updateCategory, deleteCategory, getCategory, listFrameUsers |
| albums | `albums create`, `albums rename`, `albums delete`, `albums add <photo>…`, `albums remove <photo>…` | createAlbum, updateAlbum*, deleteAlbum, addPhotosToAlbum*, removePhotosFromAlbum* |

`*` captured → one probe each before implementing. `family delete` and
`chores bulk-delete` get a confirmation prompt (destructive, family data).

## Wave 3 — settings and account (~1 release)

The per-domain notification settings trio is the theme: get is read-only,
update is one PUT/PATCH each.

| Domain | New verbs | Wire ops |
|---|---|---|
| settings | `notifications event|messages|tasks [show|set …]` | get/updateEventNotificationSettings, get/updateMessageNotificationSettings*, get/updateTaskNotificationSettings |
| household | `household show`, `household set …` | getHouseholdConfig, updateHouseholdConfig (both verified) |
| devices | `devices config`, `devices config set …`, `devices alarms delete <ref>` | getDeviceConfig*, updateDeviceConfig*, deleteAlarm* |
| account | `account show`, `account set …`, `reminders show|set`, `logout --revoke` | getUser, updateUser*, updateUserProfile*, setPushNotifications*, setMarketingEmails*, get/updateReminderProfile, oauthRevoke* |
| frame-type lists | `frames --kind calendar|photo` | listCalendarFrames, listPhotoFrames |

`*` captured → probe first. `logout --revoke` pairs with login (revokes the
token server-side; the local store is cleared either way).

## Wave 4 — the photo pipeline (~1 release, the hardest)

- `photos upload <file> [--album A] [--caption S]`: the two-step flow —
  getCloudUploadCredentials → upload the bytes → notifyMediaUpload. The
  library proves the shape; the CLI implements it in Blood (a real TLS
  upload path — the risky part, budgeted as its own effort).
- `photos delete <id>…` (bulkDeletePhotos*), `photos copy <id> --to <frame>…`
  (copyPhotoToFrames*), `photos comments <id>` / `photos comment <id> <text>`
  / `photos comment delete <id>` (the comment trio*), `photos likes <id>`.

## Wave 5 — stragglers (captured; probe → implement)

- Source-calendar management: `calendar sources show/set-default/delete/edit`
  (5 ops) + `calendar sources categories` (the categorizations read).
- Sleep schedule blocks: `devices sleep-blocks` CRUD (4 ops, captured).
- `lists items bulk-delete`, `lists items move` (bulk/position ops).
- `lists items section-update` (bulkUpdateListItemsSection*).
- `activities` (listActivities — an account activity log read).
- Webcal subscription: `calendar add-webcal <url>`*.

## Explicitly not covered (decision of record)

- Verb-alternative rows (updateCalendarEvent/updateList/updateListItem PUTs,
  updateDevicePut, updateTaskBoxItemPatch, updateFrame) — the CLI covers the
  feature via its verified PATCH/PUT twin; the matrix's coverage test should
  credit feature parity, not row parity (small generator tweak, wave 1).
- `plus_access` — Plus subscription state is read-only and terminal-irrelevant
  unless you ask for a `plus` noun.

## Accounting

142 rows = 63 covered + 6 verb-duplicates + 73 features. Waves 1-5 cover all
73.

## Release policy (Devin, 2026-12-30)

**NO tag or release until full coverage.** All waves iterate locally
(`blood build`/`test`/`lint` + live probes); the runners run once, at the
single v0.6.0 release when every wave is landed. That release carries
proper release notes (feature-complete summary, not a placeholder) and the
v0.6.0 tag name. Wave-1's premature tag+release was deleted on correction;
its commits stay on main and fold into the final v0.6.0.
