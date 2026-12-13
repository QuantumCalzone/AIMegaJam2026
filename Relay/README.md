# Relay

The relay lets a judge play **No Humans On Set** without their own API keys. It is a Cloudflare Worker. It holds our provider keys as Worker secrets, checks each request from the game, forwards the request body unchanged to the provider and returns the provider's reply. It is the server half of T21 (details in [Docs/tasks/T21.md](../Docs/tasks/T21.md)). The game half (calling the relay, the key-entry screen) was built in T18.

There are no keys in this folder, and none may ever go in git. Players who enter their own keys call the providers directly. Their keys never go to the relay.

## Files

| File | What it is |
|---|---|
| `src/index.js` | The Worker: the checks, the forwarding, the `Limiter` Durable Object that counts calls, and the `Stats` Durable Object that stores analytics events. |
| `src/dashboard.html` | The play stats page that the Worker serves at `/dashboard` (T117). One file with everything inline. See "Dashboard". |
| `relay.config.json` | The allow-list: providers, endpoints, auth style, secret names, models, `max_tokens` caps, limits, and the analytics events and their fields. |
| `wrangler.toml` | The Worker's name, entry point and Durable Object bindings. No keys. |
| `.dev.vars.example` | The secret names, for running it locally. Copy it to `.dev.vars`. Git ignores `.dev.vars`. |
| `package.json`, `.node-version` | Pin wrangler (4.162.0) and Node 22 for the Cloudflare build. |
| `test/curl-tests.sh` | The curl tests. |
| `test/seed_dashboard.py` | Sends made-up play stats to a local relay, to look at the dashboard. It refuses any address but `127.0.0.1` or `localhost`. |
| `test/dashboard-shots.mjs` | Takes full-size screenshots of the dashboard on a local relay, at 1600 and 375 px wide in light and dark mode, with a headless Chrome or Edge. It says whether the page scrolls sideways. |

## How the game calls it

**`POST /`** with `content-type: application/json` and this body:

```json
{
	"provider": "anthropic",
	"session": "3f2a9c0e8b7d4e1fa6c5b2d9e0f1a2b3",
	"body": { "model": "claude-haiku-5-5", "max_tokens": 2000, "system": "...", "messages": [ ... ], "output_config": { ... } }
}
```

- `provider` is a provider id from `relay.config.json`. The game keeps the persona-to-provider map in its own data files. These ids never show on screen.
- `session` is 8 to 64 letters, digits, `-` or `_`. Make one per show, for example with the `New Guid` node.
- `body` is exactly the request body the game would send to the provider directly. The relay adds the auth headers (and `anthropic-version` for Anthropic). The game sends no keys and no provider headers.

**On success** the reply is the provider's reply, unchanged, so the game parses it the same way as a direct call.

**Free mode** costs nothing, for local testing. Add `"free": true` to the request. The relay runs every check (the request shape, the model allow-list, `max_tokens`, the limits) but calls no provider and needs no key. It answers with a canned reply in that provider's exact response shape (a Messages reply or a Chat Completions reply), with `"relay_free": true` at the top and zero usage. The reply text is a valid game reply, made from `free_mode.json`: `speech` a canned line for the ask's phase (or, for the input step, the player's `typed` text cut to 15 words), at most one stage action in a scene turn, `vote` a random name from the ask's `options` with a canned `reason` and, in a vote, the `tell` that `free_mode.json` pairs with it (`""` everywhere else, T60), now and then a `pass` in Free Talk, and `emotion` (T76) a weighted pick from the phase's `emotions` list, or for the input step the pick of `emotion_keywords` for the typed line (T77). Free calls are counted apart from real ones (`limits.free`), so they never use up the real budget. `GET /health` says `"free_mode": true`. The reply text comes from `Content/NHOS/Data/free_mode.json` (lines, vote reasons and stage actions per phase; the relay bundles it at build time). **In the game** (since T18), **Test for Free** no longer calls the relay: `BPC_LLMClient` builds the same kind of reply from `free_mode.json` itself, with no LLM call. **Play** (Play via Relay until T93) sends every ask here for real, as `{provider, session, body}` with one session id per show. **Play with my own API keys** calls the providers directly with the player's keys. The relay's free mode stays for `Tools/check_prompts.py --relay --free` and `test/curl-tests.sh`.

The game's own **Test for Free** doesn't use this flag: it builds its replies itself and makes no LLM call. A packaged build still sends analytics events to `/event` in Test for Free, as in every mode, unless `Local/switches.json` has `"analytics": "off"` (T68).

**On failure** the reply is always this shape (which matches Anthropic's error shape, so the existing `type: "error"` check in `BPC_LLMClient` already catches it):

```json
{ "type": "error", "error": { "type": "budget_used_up", "message": "The free AI budget for today is used up. ...", "source": "relay" } }
```

`error.message` is safe to show to the player: it never names a provider or company. `error.detail`, when present, says which check failed, for logs. Provider errors are never passed through, because their text names the provider; the relay sends `provider_error` with `upstream_status` instead.

| `error.type` | When | HTTP status |
|---|---|---|
| `bad_request` | Not JSON, wrong content type, too large, an extra field, a model not on the allow-list, `max_tokens` missing or over the cap, streaming, non-text content (images, tools); for `/event`, an event or field not on its allow-list | 400 |
| `unknown_provider` | A provider id that isn't in the config | 400 |
| `provider_unavailable` | The provider has no secret set, or no models listed | 503 |
| `session_limit` | This session id has used its calls for the day | 429 |
| `player_limit` | This player's address has used its calls (or, for `/event`, its events) for the day | 429 |
| `budget_used_up` | Everyone together used the day's calls, or this provider used its tokens for the day | 429 |
| `provider_error` | The provider answered with an error or didn't answer | 502 |
| `relay_error` | A bug in the relay | 500 |
| `not_found` | Any other path or method | 404 |

The game can't read HTTP status codes (the `HttpBlueprint` nodes don't give them), so it must branch on `error.type`. The statuses are for curl and logs.

**`GET /health`** returns `{ "ok": true, "providers": ["anthropic", "openai", "xai"], "budget_left": true, "free_mode": true, "down": [{ "provider": "meta", "why": "check: upstream status 401", "at": "2026-11-17T23:08:01.831Z" }] }`. Since T93, `providers` lists only the providers that work: the provider has its secret and models, its **last outcome** succeeded, and its `daily_tokens` aren't used up. `down` lists the others and why, for logs and curl only; the game never reads it, and never shows a provider's name with a reason. `budget_left` is false once everyone together has used the day's `daily_calls`.

- **The last outcome** is the newest of: a real call through the relay (success = the provider answered 2xx; an error status or no reply is a failure), or a check. The `Limiter` keeps it per provider (`health:<id>`), and keeps it across the UTC day change.
- **A check** runs when a provider's last outcome is older than `health.stale_seconds` (300 s, 5 minutes; the var `HEALTH_STALE_SECONDS` overrides it). The next `GET /health` claims it, so each provider is checked at most once per 5 minutes for all players together (a claim lasts 30 s, so a check that dies is retried). That request waits for the check (about 1 s); the others use the last outcome meanwhile. A check is the smallest call the provider's API takes: the first model in its `models`, `max_tokens` 1 (16 for `openai`, which answers a 1-token cap with a 400), the one-word prompt `Hi`, and its `force` fields. Checks never count as calls or against any limit. Their tokens are logged (`relay: check <id> status <n> tokens <n>`) and counted apart (`check_tokens:<id>`), not in `daily_tokens`.
- **What the checks cost.** At most 288 checks per provider per day (1,152 in all), and only while someone has the title open and no real call has refreshed that provider in the last 5 minutes. Tokens per check, measured in `wrangler dev` on 2026-11-17: `anthropic` 12, `openai` 17 to 18, `xai` 186, `meta` 10. The worst case is about 65,000 tokens a day, about $0.14 a day even at each model's output price (prices in `Docs/tasks/T16.md`), and `xai` is $0.13 of it. A busy day costs less, because real calls keep the outcomes fresh.
- **How a broken provider shows up.** A bad key, no credit, a model that's gone or a provider that's down fails its next real call or check. It then drops out of `providers` at once (a real call) or within 5 minutes of its last good outcome (a check), and it comes back the same way. Tested in `wrangler dev` with one provider's key made bad (T93): it dropped out 166 s after the restart (300 s after its last good outcome), came back 302 s after the key was fixed, and a real call with the bad key dropped it at once.

**In the game (T93):** the title calls `/health` when it opens and every 60 s while it is up. **Play** turns on when `providers` has at least 3 entries and `budget_left` is true (the same floor as `BP_Show.DrawCast`); otherwise it stays greyed out with a line from `errors.json` (`title_too_few_labs`, `title_budget_used_up`, `title_no_reply`). A click checks once more; if the answer changed since the last check, the game shows its "AI service unavailable" screen, which offers key entry and Test for Free. A relay show seats only the providers in `providers`. In the middle of a show, `session_limit`, `player_limit`, `budget_used_up` and `provider_unavailable` (and a relay that stops answering) bring up the same screen with `error.message`. Before T93, `providers` listed every provider with a secret and models, whether or not it answered, and the game checked only on the click.

## Analytics events (`POST /event`, `GET /stats`)

Since T67 the relay also collects the game's play stats, because it is the one server we run. The relay itself only sees Play: Test for Free makes no network call to it for asks, and Play with my own API keys calls the providers directly. So the game reports for itself, in every mode (T68 and T69 add the sending).

**`POST /event`** with `content-type: application/json` and this body (2 KB at most):

```json
{
	"player": "9f1c2a7e4b3d4e6fa0b1c2d3e4f5a6b7",
	"session": "3f2a9c0e8b7d4e1fa6c5b2d9e0f1a2b3",
	"build": "2026-11-20-10f8540",
	"mode": "free",
	"event": "phase",
	"fields": { "phase": "free_talk_1", "scene": 2 },
	"test": false
}
```

- `player`: 32 hex digits, an anonymous id the game makes on its first launch. Stored lower case.
- `session`: 8 to 64 letters, digits, `-` or `_`. The show's session id, or one made at launch for events before a show.
- `build` (up to 20 characters), `mode` (`free`, `relay`, `keys` or `""`), `fields` and `test` (true or false) may be left out.
- `build` is the `build` field of the game's `llm.json` (T111): a build that `Tools/deploy_itch.py` made sends its version label, `<commit date>-<short sha>`, the label of its file on itch.io (for example `2026-11-20-10f8540`); the editor and builds packaged by hand send `local`; builds from before T111 sent `2026-11-15`. See "Deploys to itch.io" in `Docs/Builds.md`.
- `event` and its `fields` must be on the allow-list in `relay.config.json` (`events.allowed`). Each field has a type and a cap (a string's length, a number's range), and every field may be left out. Anything else is a `bad_request` in the usual error shape: an unknown event, an extra field, a wrong type, a number out of range, a string over its cap, a body over 2 KB.

| Event | Fields |
|---|---|
| `launch` | `launches` (1 to 1,000,000), `first_seen` (up to 10 characters, the UTC date) |
| `mode`, `show_start`, `analytics_off` | none |
| `phase` | `phase` (40), `scene` (0 to 99) |
| `show_end` | `result` (20), `reason` (40) |
| `calls` | `provider` (20), `model` (60), `calls`, `failed` (0 to 100,000), `tokens_in`, `tokens_out` (0 to 100,000,000) |
| `error` | `kind` (40) |
| `unsupported` | `words` (80), `source` (10), `phase` (40) |

The answer is `{"ok": true}`. An event never calls a provider and never counts against the call limits. A show's drop-off point is the last `phase` it sent, so there is no quit event (the game can't send anything when its window closes).

**What the game sends (T68).** A show's events are `mode` (when no mode was picked on the title), `show_start`, a `phase` as each phase shows on screen, `calls` and `show_end`. The phases, in show order, are `scene_prep`, `turn_1` to `turn_3`, `free_talk_1` and `free_talk_2`, `last_word` (only when someone was named in Free Talk's final round), `vote` and `reactions` for each scene, then `closing`, each with its `scene`. A show with a `show_start` and no `show_end` stopped at its last `phase`. `calls` events come at each Scene Prep and at the end screen, one per provider and model, so a show that stops mid-scene still has the counts of every scene before it. `launch` uses the session id the game made at launch; every other event uses the show's.

**What is stored:** the UTC time, the anonymous player id, the session id, the build, the mode, the event and its fields (phases, call counts and tokens per provider and model, error kinds, a few words naming an unsupported action), the `test` flag, and the relay's day-salted hash of the address (`hashIp`, the same one the call limits use), which never leaves the store. Never the address, typed text, keys, names or anything from the player's accounts or machine.

**The store** is a SQLite Durable Object, `Stats` (binding `STATS`, migration `v2`), apart from the `Limiter`, which clears itself every UTC day. `Stats` keeps every event until someone deletes it. It fits the free Workers plan: each event writes about two rows (the event and the address's count), against 100,000 rows written a day, and the 5 GB of storage holds millions of events. Why this store and not Workers Analytics Engine is in `Docs/tasks/T67.md`, under "Findings".

**The limit:** `limits.ip_daily_events` (500 a day per address, about 20 shows), apart from the call counts. Events with `"test": true` are counted apart from real ones, so tests never use up a player's allowance. A refused event answers `player_limit`, like a call. Override the limit with the var `IP_DAILY_EVENTS`, the same way as the call limits.

**`GET /stats`** answers the stored events, oldest first, a page at a time: `{"ok": true, "events": [{"id", "ts", "player", "session", "build", "mode", "event", "fields", "test"}], "next": <id or null>, "ignore_players": [<player id>, ...]}`. `ignore_players` is the relay's list of our own machines' player ids (the var `IGNORE_PLAYERS`, T117; see "Leaving out our own machines"). The relay still sends those players' events: the report and the dashboard leave them out, so a check can still see them. Parameters: `since=YYYY-MM-DD`, `test=1` (include test events; they are left out without it), `after=<id>` (the `next` of the page before) and `limit` (1 to 5,000, 2,000 by default). It needs `Authorization: Bearer <STATS_KEY>`. Without the right key, or when the Worker has no `STATS_KEY` of 16 characters or more, it answers `not_found`, like any unknown path.

### The report

`Tools/analytics_report.py` (Python 3.10+, no packages) reads `/stats` and prints text; the dashboard (see "Dashboard") shows the same numbers in a browser. The report prints the players (and how many came back: `launches` over 1, or seen on two or more days), players and shows per mode, the drop-off (shows that reached each phase, the `show_end` results, and the last phase of shows that never ended), calls per provider and model with failures and tokens, errors by kind, and the most common unsupported actions. Since T111 it also lists the builds (players, shows and events per build, newest first by the build's first event) and marks the releases: version labels whose commit is on `main` (`git merge-base --is-ancestor` against `origin/main` as last fetched, when the script runs in the repo; `?` when git can't tell). `local` and the old `2026-11-15` are not releases.

```bash
python Tools/analytics_report.py
```

```bash
python Tools/analytics_report.py --since 2026-11-20 --test
```

```bash
python Tools/analytics_report.py --build 2026-11-20-10f8540
```

`--since` starts at that UTC day. `--test` adds the test events, which are left out otherwise. `--build <label>` reports one build's events alone (a version label as the builds table lists it, or `local`). It reads the key from `Local/stats.json` (an example is in `Docs/stats.example.json`), never from `Local/llm_key.json`, which ships next to the packaged game. The relay address comes from that file's `relay`, or else from `relay` in `Content/NHOS/Data/llm.json`.

**Leaving out our own machines:** there are two lists of player ids, and the report leaves out the players on either one. It says how many events it left out; the events stay on the relay. The game prints its player id in the log (T68). The game sends events only from packaged builds, never from the Unreal Editor, except test-marked events for checks (T68).

Since T116 each of our machines also has a marker file, so that no list is needed for a new build: `NoHumansOnSet/machine.json` in the machine's Documents folder (on a Mac, the app's own: `~/Library/Containers/com.YourCompany.AIMegaJam2026/Data/Documents/`). Copy it from `Docs/machine.example.json`. With `"analytics": "test"`, every packaged build on that machine sends its events as test events, whatever player id the build has; with `"off"`, it sends nothing. The game's log line `NHOS: ANALYTICS ... machine=<off|test|none> ... marker=<path>` says what the build read and where it looked. The two lists below cover the events from before the marker, and a machine that has none.

- **On the relay (T117):** the Worker variable `IGNORE_PLAYERS`, player ids separated by commas. `GET /stats` answers it as `ignore_players`, so the dashboard and every machine's report use the same list. The ids are anonymous, so it is a plain Text variable, not a secret. Set it in the Cloudflare dashboard: **Settings > Variables and secrets > Add variable**, name `IGNORE_PLAYERS`, type Text, then **Add variable and deploy**. `keep_vars` in `wrangler.toml` keeps it across deploys. An entry that is not 32 hex digits is dropped. The first ids to add are this PC's, from T68's findings: the editor's `04fdad454871396e06204ca99147e9f0` and the package's `57522c4c49c7c264112a798edc66b745`. They cover the events from before T116, whose marker file makes every event from our machines a test event.
- **On one machine:** `ignore_players` in `Local/stats.json`. Only that machine's report reads it; the dashboard does not.

**Setting up the key (once):**

1. `python Tools/analytics_report.py --new-key` writes `Local/stats.json` with a fresh 64-character key. It prints no key.
2. Open `Local/stats.json`, copy `stats_key`, and in the Worker's **Settings > Variables and secrets > Add variable**, name it `STATS_KEY`, tick **Secret**, paste the key and click **Add variable and deploy**.
3. Copy the same `Local/stats.json` to each machine that runs the report. Never commit it or paste the key in chat.

## Dashboard (`GET /dashboard`)

Since T117 the relay serves the play stats as a page, at `<the relay's address>/dashboard`. The page shows the same numbers as the report, on any device, with no machine left on. **It goes live with the next release**, because the relay deploys from `main` (see "Deploy"). Until then the deployed relay answers `not_found` there.

**The key.** The page itself holds no data and needs no key, so anyone can load it. It asks for the stats key (`stats_key` in `Local/stats.json`, the Worker's `STATS_KEY`). Paste it once: the page keeps it in that browser's `localStorage` and reads `GET /stats` with it. "Forget key" removes it. A wrong key says "Wrong key", and the page asks again. Never paste the key on a device that isn't yours.

**What it shows by default: the prod game only.** An event counts when all of these hold:

- It is not a test event (`"test": true`; T67, T68). The page doesn't even read those.
- Its player is not on the relay's ignore list (`IGNORE_PLAYERS`; see "Leaving out our own machines"). The page doesn't read `ignore_players` in anyone's `Local/stats.json`.
- Its build is not `local` (the editor, or a build packaged by hand; T111).

Release labels (`YYYY-MM-DD-<sha>`) count, and so does the old label `2026-11-15`, which the jam's file and the first release both send. The relay can't tell a release from a dry run by its label; only our own machines play dry runs. Under the controls, the page says how many events it left out.

**What is on it:** four numbers (players and how many came back, shows and how many reached the end, AI calls and failures, errors), then players per day (new, and came back), shows per day, shows per mode, how far shows got (shows that reached each phase), how shows ended (`show_end` results, and the last phase of shows that never ended), errors by kind, the most common unsupported actions, calls and failures per provider and model, and the builds, newest first. Every chart has a table under "Show as a table". Days are UTC.

**The controls:**

- **Start date** sets `since`; "All time" clears it. The day charts go back 120 days at most.
- **Build** shows every prod build together, or one build alone.
- **Show test events and ignored players** is for checks. It counts everything the relay holds: test events, ignored players and `local` builds. A yellow line says that this is not the prod view.
- **Refresh** reads the events again. The line at the bottom of the page says how many events it read and how long that took.

**How it is kept safe.** The key lives in the page's storage, so the page loads nothing from outside: one file (`src/dashboard.html`) with its script and style inline, charts drawn as inline SVG. The Worker sends it with a `Content-Security-Policy` that allows only that script and style (by a nonce made new for each answer) and calls to this relay's `/stats`, and nothing else: no other address, no frame, no form target. Every piece of data goes into the page as text, never as HTML, because unsupported actions hold words that players typed.

**Scale.** The page reads every event and works out the numbers in the browser, as the report does. On a local relay, 100,000 events took about 1 second to read and draw (T117's findings). If a read on the deployed relay ever takes more than a few seconds, the fix is a summary answer that the `Stats` store works out; the page doesn't need one yet.

**See it locally** with made-up events:

```bash
cd Relay
npm install
printf 'STATS_KEY=%s\nIGNORE_PLAYERS=%s\n' "any-local-key-of-16-or-more" "eeeeeeeeeeeeeeeeeeeeeeeeeeeeeeee" > .dev.vars
npx wrangler dev --var IP_DAILY_EVENTS:100000
```

```bash
python Relay/test/seed_dashboard.py
python Relay/test/seed_dashboard.py --backdate
```

Then open `http://127.0.0.1:8787/dashboard` and paste the local key. The first command sends about 1,300 made-up events (it needs the high event limit above). The second spreads them over 14 days in wrangler's local store; if it says it can't change the store, stop the relay, run it again and start the relay again. The script's docstring says which player is the ignored one, which is on a `local` build and which sends test events. `.dev.vars` is ignored by git; if you already have one with provider keys, add the two lines to it by hand.

For screenshots at full size (1600 and 375 px wide, light and dark), put the local key in a stats.json (`{"relay": "http://127.0.0.1:8787", "stats_key": "<the local key>"}`, outside the repo or in `Local/`) and run the line below. It needs Chrome or Edge, and it says for each size whether the page scrolls sideways.

```bash
node Relay/test/dashboard-shots.mjs <path to that stats.json> <folder for the screenshots>
```

## Limits

All counts are for one UTC day, and a new day clears them. They live in one Durable Object, so they are exact.

| Limit | Config key | Default | Why |
|---|---|---|---|
| Calls per session id | `limits.session_calls` | 150 | A show is about 55 calls, so this is two or three shows. |
| Calls per player address | `limits.ip_daily_calls` | 600 | About 10 shows. Stops one person from making new session ids to use the whole budget. The address is stored only as a hash salted with the day. |
| Calls for everyone | `limits.daily_calls` | 5000 | About 90 shows a day. |
| Tokens per provider | `providers.<id>.daily_tokens` | 8,000,000 | A show is about 300,000 tokens across all seats. Input and output count the same. |
| `max_tokens` per call | `providers.<id>.max_tokens_cap` | 2000 | The game asks for 2000 (`Content/NHOS/Data/llm.json`). |
| Request size | `max_body_bytes` | 64 KB | The largest ask is about 22 KB. |
| Analytics events per player address | `limits.ip_daily_events` | 500 | About 20 shows. Test events are counted apart. See "Analytics events". |
| Event size | `events.max_body_bytes` | 2 KB | An event is a few hundred bytes. |

These limits are not a spending cap. **Set a hard monthly spending limit at every provider's console too.** That is the real cap if something goes wrong.

To change a limit without editing the config, add a Text var in the dashboard (**Settings > Variables and Secrets**): `SESSION_CALLS`, `IP_DAILY_CALLS`, `DAILY_CALLS`, `DAILY_TOKENS` (one value for every provider) or `IP_DAILY_EVENTS`. Delete the var to go back to the config value. Locally, pass the same names to `wrangler dev` with `--var NAME:value`.

## The allow-list (`relay.config.json`)

Each provider entry has:

- `shape`: `anthropic` (the Messages API) or `chat` (the Chat Completions shape).
- `endpoint`: the URL the relay posts to.
- `auth`: `x-api-key` (sends `x-api-key` and `anthropic-version: <api_version>`) or `bearer` (sends `Authorization: Bearer <key>`).
- `secret`: the name of the Worker secret that holds the key.
- `models`: the model ids the game may ask for. Any other model is a `bad_request`. An empty list turns the provider off.
- `max_tokens_field`: `max_tokens` or `max_completion_tokens`, whichever that provider uses. The field is required.
- `max_tokens_cap`, `daily_tokens`: see Limits.
- `body_keys`: the only top-level body fields allowed. `stream` is allowed only as `false`.
- `roles`: the message roles allowed.

### The models (checked against each provider's own docs on 2026-11-14)

Each is the cheapest current model that its provider documents as supporting Structured Outputs (a strict JSON schema) through Chat Completions or the Messages API. T16 may change the picks; keep `models` in step with the model ids in the game's data files, or the relay refuses the game's calls.

| Provider id | Model | Price per 1M tokens (in / out) | Endpoint | Token field | Notes |
|---|---|---|---|---|---|
| `anthropic` | `claude-haiku-5-5` | see the price table in `Docs/tasks/T16.md` | `https://api.anthropic.com/v1/messages` | `max_tokens` | JSON through `output_config.format` |
| `openai` | `gpt-6-luna` | $0.10 / $0.50 | `https://api.openai.com/v1/chat/completions` | `max_completion_tokens` | Reasoning model, default effort `medium`; send `reasoning_effort: "none"` (also `low` … `max`). The token cap includes reasoning tokens. |
| `xai` | `grok-4.3` | $1.25 / $2.50 | `https://api.x.ai/v1/chat/completions` | `max_tokens` (not stated in the docs; the test confirms it) | Reasoning, default effort `low`; values `none`, `low`, `medium`, `high`, `xhigh`. The company now brands itself SpaceXAI; keys come from `console.x.ai`. The console's only cheaper chat model, `grok-build-0.1` ($1.00 / $2.00), rejects `reasoning_effort` (400) and spent 967 reasoning tokens and 8.4 s on a one-line reply ($0.0023, against $0.00036 for `grok-4.3` at `none`), so it costs more in practice. |
| `meta` | `muse-ember-1.0` | $0.10 / $0.50 | `https://api.meta.ai/v1/chat/completions` | `max_completion_tokens` (`max_tokens` is a deprecated alias) | Reasons by default (583 reasoning tokens on a one-line reply); send `reasoning_effort: "minimal"` (63 tokens). `"none"` returns 400. Meta's hosted API is now the "Meta Model API" with Muse models, not Llama (`llama.developer.meta.com` redirects to `dev.meta.ai`). Keys come from `dev.meta.ai`. |

**The relay forces the cheapest effort.** Each provider's `force` fields in `relay.config.json` are set on every request, whatever the game sends: Anthropic `output_config.effort: "low"`, OpenAI and SpaceXAI `reasoning_effort: "none"`, Meta `reasoning_effort: "minimal"`. This is the only change the relay makes to a body.

All three Chat Completions providers take structured output as `response_format: {"type": "json_schema", "json_schema": {"name": "reply", "schema": <reply_schema>, "strict": true}}`. The game's `reply_schema` already meets their strict rules (every property required, `additionalProperties: false`, enums allowed). The reply text is `choices[0].message.content`; `finish_reason` is `stop` or `length`; usage is `prompt_tokens` / `completion_tokens` / `total_tokens`.

`test/game_shape.py` sends one request shaped like the game's (system and user messages, the reply schema, the effort above) to every provider the relay has a key for, and checks that the reply parses with every schema field: `python Relay/test/game_shape.py <relay address>`.

Cloudflare answers 403 to Python's default `Python-urllib` User-Agent, so the script sends its own. curl and an Unreal-style User-Agent get through.

## Deploy (Workers Builds: nothing to install)

Cloudflare builds and deploys the relay from GitHub on its own machines, so nobody needs Node.js or wrangler on their computer. You need a Cloudflare account (the free Workers plan is enough: it includes Durable Objects with SQLite storage). Each deploy needs the person's OK, because every push to the connected branch deploys.

**Status:** deployed on 2026-11-14 as `nhos-relay` in our Cloudflare account, built from `noHumansOnSet` (renamed `dev` on 2026-11-17), with all four secrets set. **Since 2026-11-17 the Worker's Production branch is `main`**, the release branch (step 4 below): Workers Builds deploys the relay only when a release reaches `main` ("Releases" in `CLAUDE.md`). The first release (T91, 2026-11-19, `main` at `10f8540`) was the first push that gave `main` a `Relay/` folder; the live `/health` right after it answered `ok` with all four providers, budget left and none down. So every release also redeploys the relay from `main`, and relay changes on `dev` go live with the next release. A relay change that must go live before a release is deployed from a machine with wrangler, after the person's OK: `npx wrangler login`, then `npx wrangler deploy` in `Relay/` (see the end of "Run it locally"). The login waits for the browser to call back to `localhost:8976`, so run it in your own terminal: a sandboxed agent shell can't take that connection. The last such deploy was T93's, on 2026-11-17 from the Mac (version `170482bb`); the live `/health` then listed all four providers. The curl tests passed against it (23 of 23), and `test/game_shape.py` passes for all four providers with the efforts in the table: `anthropic` 1.6 s, `openai` 1.8 s, `xai` 2.2 s, `meta` 2.3 s (one short reply each; times vary from run to run). The address is on the Worker's page in the dashboard.

Since 2026-11-15 (T67) it also takes analytics events (`POST /event`) and keeps them in the `Stats` Durable Object; `STATS_KEY` is set, and the curl tests passed 49 of 49 against it.

**Adding a secret in the dashboard:** use **Add variable and deploy**, not **Save**. Save only makes a new version; the live one keeps the old secrets until you promote the new version under **Deployments > (version) > Promote version**.

**How it was set up (to do it again, for example in another account):**

1. **Workers & Pages > Create > Connect GitHub.** Authorize the "Cloudflare Workers and Pages" GitHub app and install it on **Only select repositories**: `QuantumCalzone/AIMegaJam2026`.
2. Pick the repository, then set:
   - **Project name:** `nhos-relay` (it must match `name` in `wrangler.toml`).
   - **Build command:** empty. **Deploy command:** `npx wrangler deploy` (the default).
   - **Enable Preview builds:** off.
   - **Advanced settings > Path:** `Relay`
3. Click Deploy. The create form has no branch choice, so this first build runs on `main` and fails if `main` has no `Relay/` folder yet. That is fine.
4. **Settings > Builds > Production branch:** pick `main`, the release branch (decided 2026-11-17), and save. "Retry build" rebuilds the old commit, so start a new build with a push to that branch, or add a **Deploy Hook** for the branch, `curl -X POST` its URL once, and delete the hook.
5. **Settings > Variables and secrets > Add variable:** `ANTHROPIC_API_KEY`, tick **Secret**, paste the key, "Add variable and deploy". Do the same for `OPENAI_API_KEY`, `XAI_API_KEY` and `META_API_KEY` when T16 adds those providers. Keys never go in chat, git or a command line.
6. The address is on the Worker's page, `https://nhos-relay.<account subdomain>.workers.dev`. Put it in `relay` in `Content/NHOS/Data/llm.json`.

**Every push to the production branch redeploys** (the build watch path is `*`). That is harmless, because the code only changes when `Relay/` does. The build log shows a warning that the local config differs from the dashboard (vars, compatibility date); with `keep_vars = true` the dashboard vars and secrets stay, as the limit tests showed.

`wrangler.toml` has `keep_vars = true`, so vars and secrets set in the dashboard survive every deploy. `.node-version` asks the build for Node 22, which wrangler 4.162 needs.

**Before you submit:** set a hard spending limit at every provider's console, and decide the daily limits for judging week. Both were settled on 2026-11-15 (T21): the limits are set at all four providers, and judging keeps the default limits above.

**To take it down fast** (for example if the bill climbs): delete a secret in the dashboard, which turns that provider off at once, or delete the Worker. **Logs:** the Worker's **Logs** tab (observability is on).

## Test it

**Free mode, the default: no tokens.** From the repo root (Git Bash, or any shell with curl, bash and Python):

```bash
bash Relay/test/curl-tests.sh https://nhos-relay.<account subdomain>.workers.dev
```

```bash
python Relay/test/game_shape.py https://nhos-relay.<account subdomain>.workers.dev
```

The curl tests check `/health`, one free call per provider in the config, eleven bad request shapes, an unknown provider, that no error text names a provider, the free session limit (151 calls, a few seconds), that a free vote picks a name from `options`, that free replies carry an `emotion` from `emotes.json` (for the input step, the keyword table's pick: `neutral` for "hello there", T77), and that a free vote names a `tell` (T60). Since T67 they also check analytics events, every one with `"test": true`: three good events are taken, fourteen bad shapes are refused with the right reason, `GET /event` is not a route, and `/stats` answers `not_found` without the key or with a wrong one. Since T117 they check the dashboard page too: `/dashboard` answers HTML that holds no player id and loads nothing from outside, and its `Content-Security-Policy` header carries the script's nonce, has no `unsafe-inline` and lets the page call only `/stats`.

- **Reading events back** needs the key: the script reads `Local/stats.json` from the repo, or the file you name with `--stats-config <path>`. It then checks that the good events are stored, that the address hash is never read back, that test events are left out without `test=1`, that `/stats` answers `ignore_players`, and that `Tools/analytics_report.py` shows the test event with `--test` and not without. With no key file, those checks are skipped (the summary line counts them).
- **The event limit** is per address per UTC day, so a test that trips it can run only once a day. It runs only with `--events-limit <n>`, where `n` is the relay's `IP_DAILY_EVENTS`. Against the deployed relay: add a Text var `IP_DAILY_EVENTS` = `3` with **Add variable and deploy**, run `bash Relay/test/curl-tests.sh <address> --events-limit 3`, then delete the var. That trips only this address's count of test events for the day. Locally: `npx wrangler dev --var IP_DAILY_EVENTS:5`, then `--events-limit 5`. `game_shape.py` sends a request shaped like the game's to every provider and checks that the reply parses with every schema field.

**Real mode: spends tokens.** Add `--real` to either script. `game_shape.py --real` makes one call per provider that has a key. `curl-tests.sh --real` also trips the real limits, so first lower them:

1. In **Settings > Variables and Secrets**, add two **Text** vars: `SESSION_CALLS` = `2` and `DAILY_CALLS` = `8`, with **Add variable and deploy**.
2. Run `bash Relay/test/curl-tests.sh <address> --real`. It makes up to 8 real calls of at most 16 tokens each.
3. Delete the two vars, so the limits in `relay.config.json` apply again. To run it again on the same UTC day, raise `DAILY_CALLS` above the day's count plus 8 first.

## Run it locally (optional)

Only if you want to test changes before you push. You need Node.js 22 or later.

```bash
cd Relay
npm install
cp .dev.vars.example .dev.vars
```

Paste the keys you have into `Relay/.dev.vars` (git ignores it). For the analytics tests, also add a line `STATS_KEY=` with any local key of 16 characters or more, and put the same key in a stats.json whose `relay` is `http://127.0.0.1:8787` (pass it with `--stats-config`). A line `IGNORE_PLAYERS=` with player ids, separated by commas, is the local ignore list. To look at the dashboard with made-up events, see "See it locally" under "Dashboard". Then start it with low limits and run the tests in a second terminal:

```bash
npm run dev:limits
```

```bash
npm test
```

The local relay is at `http://127.0.0.1:8787`. Local counts are kept in `Relay/.wrangler/` (git ignores it). Delete that folder to reset them.

You can also deploy from your own machine instead of Workers Builds: `npx wrangler login`, then `npx wrangler secret put ANTHROPIC_API_KEY` (it asks for the value), then `npx wrangler deploy`.
