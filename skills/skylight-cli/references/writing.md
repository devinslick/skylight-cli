# Writing data

All writes are visible on the family's frame. Test with the **net-zero
cycle** pattern: create → verify → delete, and leave the account exactly as
found. Two live-API rules catch everyone:

- `recipes add` **requires** `--category` (the API refuses categoryless
  recipes with HTTP 400).
- `chores add` and `rewards add` **fan out per family member** and require at
  least one `--category <ref>` (empty category ids answer HTTP 422).

## Calendar

```shell
skylight-cli calendar add "Dentist" --start 2026-12-27T15:00:00 --end 2026-12-27T16:00:00
skylight-cli calendar add "Trip" --start 2026-12-27 --end 2026-12-29 --all-day
skylight-cli calendar edit <event-ref> --summary "Dentist (moved)"
skylight-cli calendar delete <event-ref>
```

`--start/--end` take ISO timestamps; `--all-day` drops the times. Recurring
events (`--rrule`) pass through to the wire but are rarely needed.

## Lists

```shell
skylight-cli lists add --label "Hardware store"          # kind defaults to shopping
skylight-cli lists items grocery add --label "2x4 studs"
skylight-cli lists items grocery edit-item 2222222 --done true
skylight-cli lists items grocery rm 2222222
skylight-cli lists delete 1111111
```

The completion key is `status` (`"completed"`/`"pending"`, wire-verified
2026-12-28 — a `completed: true` bool is silently ignored); `--done true`
ticks for real now. PATCH is accepted on lists and items (verified same
day), so the CLI's PATCH verb is correct as-is.

## Chores

```shell
skylight-cli chores add "Trash" --start 2026-12-27 --category 1234567
skylight-cli chores done <chore-id> --on 2026-12-27      # awards points
skylight-cli chores undone <chore-id>                    # revokes the points
skylight-cli chores edit <chore-id> --summary "New text"
skylight-cli chores delete <chore-id>
skylight-cli chores move <chore-ref> before|after <neighbour-ref>
```

`done`/`undone` move the member's star balance; the completion reply reports
points earned. Chore ids are the composite ids shown by `chores list`.

## Stars, rewards, task box

```shell
skylight-cli stars give 5 --member 1234567
skylight-cli stars take 5 --member 1234567              # negative delta
skylight-cli rewards add "Movie night" --points 20 --category 1234567
skylight-cli rewards redeem <reward-id> --category 1234567
skylight-cli rewards unredeem <reward-id>
skylight-cli rewards delete <reward-id>
skylight-cli taskbox add "Weed the garden" --points 3
skylight-cli taskbox edit <item-id> --summary "Weed the front garden"
skylight-cli taskbox delete <item-id>
```

`redeem` enforces the balance rule server-side: "Not enough points to redeem
reward." is a legitimate refusal, not a bug. Take/give are symmetric — the
balance returns to its starting value.

## Meals & recipes

```shell
skylight-cli meals sit 2026-12-27 dinner --recipe 4444444
skylight-cli recipes add "New recipe" --category <slot-id>
skylight-cli recipes edit <recipe-id> --summary "Renamed"
skylight-cli recipes delete <recipe-id>
skylight-cli recipes to-list <recipe-id>                 # ingredients → grocery list
```

A sitting can be removed from its date:
`DELETE /meals/sittings/{id}/instances/{date}` (the id is the one the create
echoed — its `data` is an array, take the first row; the bare
`/meals/sittings/{id}` is 404, not routed). It 404s on recurring parent rows
whose instance date differs — delete only ids your own create echoed. The
create itself requires the recipe (omitting it 422s) and refuses `summary`.

## Messages (nudges) — text to the frame screens

```shell
skylight-cli messages send "Dinner in 10" --to tabi                    # send now, read aloud
skylight-cli messages send "Chores time" --to tabi,devin --at 2026-12-29T17:00:00
skylight-cli messages send "Bedtime" --to logan --at 2026-12-29T19:30:00 --every daily --until 2027-01-31
skylight-cli messages edit <message-id> --body "New text" --voice off  # silent delivery
skylight-cli messages delete <message-id>                              # recurring = whole series
skylight-cli photos caption <photo-id> "Dad's pancakes"                # caption a photo
```

`--to` takes member fragments (the categories shared with stars/rewards);
`--at` omitted delivers immediately; `--every` takes daily/weekly/workdays
or a raw RRULE; `--devices` narrows which screens show it (default: all);
`--from-label` sets the sender line. **Net-zero caution:** a send-now
appears on the real screen — for tests prefer `--at` in the future plus a
prompt delete.

## Settings (arbitrary-object bodies, passed through --json verbatim)

```shell
skylight-cli notifications events set --json '{"early":false,"on_time":false,"early_minutes_before":null,"sound_on":null}'
skylight-cli notifications tasks set --json '{...}'     # task_completed/task_due objects
skylight-cli notifications messages set --json '{"nudge_reaction":{"enabled":true}}'  # NESTED object
skylight-cli household set --json '{"disney_profile_pictures":true,"disney_screensaver":false}'
skylight-cli devices config <device-ref> --json '{...}' # the tab toggles
skylight-cli account reminders --interval-weeks 12      # the reminder cadence
```

The settings bodies are server-evolving objects: read first, then send the
same shape back with your changes. The nudge (message) settings carry
nudge_reaction as a NESTED object — a flat scalar answers 422.

## Photos: upload, comments, likes

```shell
skylight-cli photos upload <file> [--caption TEXT]
skylight-cli photos comments <photo-ref>            # list
skylight-cli photos comment <photo-ref> <text>      # add
skylight-cli photos comment-delete <photo-ref> <comment-id>
skylight-cli photos likes <photo-ref>               # list ({data: null} when none)
skylight-cli photos like <photo-ref>
skylight-cli photos unlike <photo-ref>
```

The upload is a three-step pipeline: the API hands out short-lived S3
credentials, the CLI performs an AWS SigV4-signed PUT (the bucket policy
requires signing amz-sdk-invocation-id, amz-sdk-request, if-none-match
(*) and x-amz-user-agent), and POST /api/messages/uploads registers the
key + ETag. message_ids[0] is the photo's feed row id; a photo is
addressable (show/delete) only once it has finished processing.
Credentials are validated strictly before signing — a bracketed bucket
or an empty prefix refuses rather than steering the signed PUT.

## Albums

```shell
skylight-cli calendar invited                     # recently-invited emails
skylight-cli albums create "Beach 2026"
skylight-cli albums rename <album-ref> "Beach 2026, edited"
skylight-cli albums add <album-ref> --photo <photo-id>...   # album_ids plural on the wire
skylight-cli albums remove <album-ref> --photo <photo-id>...
skylight-cli albums delete <album-ref> --yes
```

## Downloads

```shell
skylight-cli photos download <message-id> [--thumbnail] [--out PATH]
skylight-cli avatars download <name-fragment> [--out PATH]
```

Fetches the signed CDN url from the listing and writes the bytes. The signed
urls are publicly fetchable — the download path carries no credentials.

## Testing discipline for agents

1. Reads are free — run them first to learn the live shapes.
2. Writes: create → verify with the matching read → delete → verify gone.
   Show the before/after in your report.
3. `stars give`/`take` must be paired (net zero on balances).
4. Never test against `devices sleep` (blanks the family's screen) or
   `messages delete` (destroys real photos); `taskbox add` and `meal sit`
   both have cleanup verbs now — create → verify → delete, always.
5. The API enforces business rules with 4xx + human messages ("Not enough
   points to redeem reward.", "Category ids is required.") — surface them
   verbatim; they're the truth, not errors to work around.
