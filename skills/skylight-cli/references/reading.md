# Reading data

Every read exits `0` with human tables (or raw JSON for document
endpoints) and `1` on failure. All commands accept `--frame <id-or-name>`
to override frame auto-defaulting.

## Account & frame

```shell
skylight-cli frames                 # id + name (+ Calendar Plus flag)
skylight-cli status                 # "logged in — tokens stored at <path>"
```

## Calendar

```shell
skylight-cli calendar events --from 2026-12-20 --to 2027-01-10 [--tz America/Chicago]
skylight-cli calendar countdowns [--tz America/Chicago]
skylight-cli calendar search <text>
skylight-cli calendar members       # family members (ids = assignment targets)
skylight-cli calendar sources       # connected source calendars (gmail, ...)
skylight-cli calendar accounts      # connected calendar accounts (email + provider)
skylight-cli calendar invited       # the frame's recently-invited emails
skylight-cli calendar member-show <member-ref>   # one member's full profile
skylight-cli notifications events|tasks|messages # the family's notification settings
skylight-cli household                           # the household config (disney toggles)
skylight-cli devices config <device-ref>         # the per-device tab toggles
skylight-cli account                             # the signed-in user (subscription/profile)
skylight-cli account reminders                   # the reminder cadence profile
```

- Times render UTC by default; `--tz` re-renders.
- Recurring events appear as per-instance rows with composite ids
  (`<series>-<epoch>`); the window filter works on instance time.
- Member labels embed a color hash (`someone@gmail.com: #51b749`) — that
  label IS the assignment target name.

## Lists & items

```shell
skylight-cli lists                  # id label kind color
skylight-cli lists items grocery    # "grocery" resolves to the Grocery List
skylight-cli lists items 1111111    # ids work too
```

Item ids are plain integers. An empty list prints `none`.

## Chores (read)

```shell
skylight-cli chores list --from 2026-12-01 --to 2027-01-31
skylight-cli chores search <text>    # the wire's chore search (param: search_query)
skylight-cli chores all [--raw]      # every chore/routine grouped by due bucket
```

Rows are per-occurrence with composite ids and a status column. **Chore ids
stay raw** — recurring occurrences carry composite ids with no reliable
label, so name resolution is intentionally not offered here. Expect hundreds
of rows for a wide window; the family chart generates one row per day per
recurring chore.

## Points, rewards, task box

```shell
skylight-cli points                 # member-id → star balance
skylight-cli rewards                # id points redeemed name
skylight-cli taskbox                # id points routine summary
```

`points` rows are per family-member category; a missing balance decodes as
`-` (no stars yet), a real zero prints `0`.

## Meals & recipes

```shell
skylight-cli meals --from 2026-11-01 --to 2026-11-02   # sittings + slots + recipes
skylight-cli meals categories       # Dinner / Breakfast / Lunch / Snack
skylight-cli recipes                # id + name
skylight-cli recipes show "nancy"   # name fragment resolves
```

The meals page joins slot names onto sittings (`Dinner  Pizza`). Wire
gotcha: meal slot display names live in `attributes.label`, not `name`.

## Devices

```shell
skylight-cli devices                # id role brightness slideshow currently_sleeping
skylight-cli devices show           # the FULL settings document (raw JSON)
skylight-cli devices alarms <id>    # alarms for a device ("none" when empty)
```

`devices show` renders the single-device document: name, timezone, sleep
schedule (`sleeps_at`/`wakes_at`), nightlight, captions, hearts, blur,
slideshow style, `current_album_id`. The **currently displayed slideshow
image is not exposed by Skylight's API** — nothing reports it.

## Messages (nudges) — text to the frame screens

```shell
skylight-cli messages list --from 2026-12-01 --to 2027-01-31 [--raw]
skylight-cli messages show <message-id>
skylight-cli messages deliveries [--from D --to D]  # the render ledger
skylight-cli photos ids
skylight-cli photos comments <photo-ref>            # a photo's comments
skylight-cli photos likes <photo-ref>                              # every photo id on the frame
skylight-cli photos caption <photo-id> <text>        # set a caption (empty string needs the API)
```

Rows: id, deliver_at (UTC), recipient member names, a `(repeats)` marker,
the body. Recurring messages expand into per-occurrence rows sharing the
parent id; `delete` on that id removes the whole series. Both window bounds
are required (`after`/`before` on the wire).

## Raw documents

`albums`, `photos`, `photos show <id>`, `avatars`, `colors` print the
API's JSON verbatim (single line — pipe through `python3 -m json.tool` for
reading). The photo feed rows carry **signed CDN urls** (`asset_url`,
`thumbnail_url`) that are publicly fetchable without auth — see
[writing.md](writing.md) for the `download` verbs.

## Pagination

`messages [--page-token T]` walks 30 rows per page. The first page needs no
token; subsequent pages pass the token from the previous response. Empty
page tokens serve a different page — never pass an empty one.
