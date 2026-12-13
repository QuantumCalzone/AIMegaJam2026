# How to work in this project

This file holds what an agent needs to build, run and check the game: the folders, the branches, the engine, the commands, how to change assets, Unreal MCP and the build rules. Read it before you build or check a task. `CLAUDE.md` has the rules for tasks, and its "Build and run" line points here.

Until 2026-12-05 this text was in `CLAUDE.md` and in "Build notes for every task" in `Docs/Plan.md`. Older files in `Docs/tasks/` name those places. Where one says to lock an asset, to claim with a lock or to write a status file, follow `CLAUDE.md` instead: the areas and the claims in `tasks/index.md` do that work now.

## Project

Unreal Engine 5.8 game project. It was created from the Blank Blueprint template (`TP_BlankBP`), so it is **Blueprint-only**: there is no `Source/` folder, no `.Target.cs` files and nothing to compile. Game logic lives in `.uasset`/`.umap` files under `Content/`, and the game reads its prompts and settings from JSON files.

| Path | What it holds |
|---|---|
| `Content/NHOS/` | The game. `Core/` has `BP_Show` (the show's logic) and `BPC_LLMClient` (every LLM call). `Stage/` has the robots and the set, `UI/` the widgets, `Maps/` the one level, `L_Stage`. |
| `Content/NHOS/Data/*.json` | Data the game reads at run time: prompts, personas, scenes, LLM settings, autoplay and free-mode lines. A build stages them as loose files, so they can change without a new package. |
| `SourceAssets/` | Source files for assets that get imported in the editor, kept outside `Content/` so Unreal doesn't import them on its own. `Audio/` holds T20's picks; `Docs/AudioShortlist.md` lists them with their licenses. |
| `Graphs/` | The DSL source last written to each Blueprint graph. See "Working with assets". |
| `Tools/` | `check_prompts.py` checks the data files and tries every ask on its provider. `check_build_secrets.py` checks that a build or its zip holds no key (see "Commands"). `deploy_itch.py` packages a commit and pushes it to the itch.io page with butler; the editor's Tools > itch.io menu runs it (see "Deploys to itch.io"). `dslpp.py` expands the DSL shorthand. `balances.py` shows what is left on every API we pay for, as a table and as a page, `Local/balances.html` (its docstring says what each provider reports); on Windows, double-click `balances.bat` to open it. `analytics_report.py` prints the play stats from the relay, with the key in `Local/stats.json`; `analytics.bat` opens them as a page, `Local/analytics.html`, with a double-click. Both pages share their look, `pagekit.py`. |
| `Docs/tasks/` | The files of the tasks up to T135, from before the tracker: `Txx.md` holds a task's Why, Steps, Done-when check, Result and findings. `Background.md` holds the findings that belong to no one task. An open task's file in `tasks/` links its file here. |
| `Relay/` | The relay: a Cloudflare Worker that holds our provider keys, so players can play without their own. Not part of the Unreal project. See `Relay/README.md`. |
| `Docs/` | The plan, the design doc (`Design/`, one file per part, listed in `GameDesign.md`), the asset list (`Assets.md`), how to package, check and upload a build (`Builds.md`), how Unreal MCP is set up (`UnrealMCP.md`), the choices that stand (`Decisions/`), this file and example files for `Local/`. |
| `tasks/`, `notes/`, `designs/`, `brief.md`, `waiting-on-you.md` | The tracker. `CLAUDE.md` explains it. |
| `Local/` | Per machine, and ignored by git: `llm_key.json` (API keys), `switches.json` (autoplay, play mode and test switches) and, on a machine that runs `Tools/balances.py`, `billing.json` (billing keys and noted balances). Copy each from its example in `Docs/`. The game also writes `progress.json` there, the stagehand's first-show flag (T61); delete it to see the first-show tips again. A git worktree has no `Local/`. |

## Branches

All work is done off the `dev` branch (called `noHumansOnSet` until 2026-11-17). Treat it as this repo's working branch: branch from it, merge into it, push to it, open pull requests against it, and diff against it when you check what changed. `main` is the production branch and the GitHub default: it holds the last release, and the editor's Tools > itch.io menu ships its tip. Push `main` only for a release, when the user says so (see "Releases"), and never force-push.

If your clone or worktree started from `main` (worktrees that the Claude desktop app makes do), it holds the last release, not the latest work. Move to `dev` before you do anything else:

- In a clone: `git checkout dev`.
- In a worktree, which can't check out a branch that the repo folder already has: `git fetch`, then, while your branch has no commits or changes of its own, `git reset --hard origin/dev`.

## Releases

`main` holds the last release, and Tools > itch.io uploads `main`'s tip, so every build on the itch.io page is a release. A release moves `main` up to the pushed tip of `dev`. It happens only when the user says so in chat: never on your own, never because a note or another session asks, and never as part of another task. GitHub has no branch rules on `main` (the user's call on 2026-11-19), so this rule is what keeps it safe.

When the user asks for a release:

1. Check that the work to ship is pushed to `dev`. Tools > itch.io > "Dry run of dev" (or `python Tools/deploy_itch.py --commit origin/dev --dry-run`) packages `dev`'s tip and runs the secrets check without uploading, so you can see that the release builds before you make it.
2. `git fetch origin`, then merge `dev` into `main` as a fast-forward, with a push alone, so no working tree changes: `git push origin origin/dev:refs/heads/main`. Git refuses it if `main` holds a commit that `dev` doesn't. Then stop and tell the user; never add `--force` or a `+`.
3. Tell the user which commit is now `main` (`git rev-parse --short origin/main`). To upload it, run Tools > itch.io > "Build and upload to itch.io" (or `python Tools/deploy_itch.py`). The file on the page gets that commit's version, `<commit date>-<short sha>`.
4. The push also redeploys the relay: its Workers Builds production branch is `main` (`Relay/README.md`, "Deploy"). A minute or two later, check that the relay's `/health` answers `"ok": true` with the providers you expect.

Other branches, such as `Take37`, are never part of a release. Leave them alone.

## Engine

Contributors work on Windows and macOS. Everyone must use **UE 5.8.4**, because assets saved in a newer engine version won't open in an older one. 5.8.4 is also the first 5.8 release reported to package Mac builds on macOS 27.

- `EngineAssociation` in the `.uproject` is `"5.8"`, which matches an Epic launcher install of 5.8 on either platform. If opening the project rewrites it (to a `{GUID}` or anything else), revert that line and never commit it.
- Engine root, written `<UE_ROOT>` below:
  - Windows launcher default: `C:/Program Files/Epic Games/UE_5.8`
  - macOS launcher default: `/Users/Shared/Epic Games/UE_5.8`
  - A custom install location may also be listed in your own `CLAUDE.local.md`. Git ignores that file; use it for notes about your own machine.
- Editor binary:
  - Windows: `<UE_ROOT>/Engine/Binaries/Win64/UnrealEditor.exe` (GUI) and `UnrealEditor-Cmd.exe` (headless and commandlets).
  - macOS: `<UE_ROOT>/Engine/Binaries/Mac/UnrealEditor.app/Contents/MacOS/UnrealEditor`, for both GUI and commandlets.
- `<PROJECT>` below is the absolute path to `AIMegaJam2026.uproject` in the repo root. On Windows, give the engine a Windows-style path (`C:/...`), not a Git Bash path (`/c/...`).

## Commands

Open the editor (Windows shown; on macOS use the macOS editor binary):

```bash
"<UE_ROOT>/Engine/Binaries/Win64/UnrealEditor.exe" "<PROJECT>"
```

Play the game in its own window, outside the editor, so a session can check the saved game while another keeps using the editor. It plays the assets as saved on disk, reads the same `Local/switches.json`, and writes its log to a second file in `Saved/Logs/`:

```bash
"<UE_ROOT>/Engine/Binaries/Win64/UnrealEditor.exe" "<PROJECT>" -game -windowed -ResX=1600 -ResY=900
```

Run an editor Python script headless (the editor must be closed if the script saves assets). On macOS, use the macOS editor binary in place of `UnrealEditor-Cmd.exe`:

```bash
"<UE_ROOT>/Engine/Binaries/Win64/UnrealEditor-Cmd.exe" "<PROJECT>" -run=pythonscript -script="<absolute path to script.py>"
```

Check the prompt and data files (Python 3.10+, no packages). `--offline` checks the files only and makes no call. With no flag, the script sends every ask to its provider with the keys in `Local/llm_key.json`, which costs money. `--relay --free` sends the asks through the relay in free mode, which spends no tokens. The script's docstring lists the other options:

```bash
python Tools/check_prompts.py --offline
```

Package a build, check it for secrets, upload it to itch.io: [Docs/Builds.md](Builds.md) has the commands and what each platform needs. In short:

- A Windows build is packaged only on Windows, a Mac build only on a Mac. Packaging compiles a small game program, even though the project has no C++.
- **Before you zip or upload any build, run `python Tools/check_build_secrets.py <build folder or zip>`.** Exit code 0 means clean. A build that anyone tested with their own keys holds those keys in its `Local/` until that folder is deleted.
- A packaged build sends real analytics events, so set `{"analytics": "off"}` in its `Local/switches.json` before you test it.
- Never archive a build into `Build/`. Builds go in `Packaged/`.

### Deploys to itch.io

Builds go to https://quantumcalzone.itch.io/no-humans-on-set with butler. In the editor, **Tools > itch.io** builds the pushed tip of `main` (the last release; see "Releases") and uploads it, and its "Dry run of dev" builds `dev`'s tip without uploading it; `Tools/deploy_itch.py` does the same by hand. It packages for the machine it runs on, in a deploy worktree next to the repo folder (`NHOS_deploy`): the PC uploads the `windows` file, and the Mac the `mac` file, whose app must also pass `codesign --verify --deep --strict` after the secrets check. Never replace, rename or delete the jam's file on the page. The details are under "Deploys to itch.io" in [Docs/Builds.md](Builds.md).

Editor log (also catches Python output and errors): `Saved/Logs/AIMegaJam2026.log` on Windows, `~/Library/Logs/Unreal Engine/AIMegaJam2026Editor/AIMegaJam2026.log` on a Mac.

## Working with assets

- `.uasset` and `.umap` files are binary. Do not edit them as text. To change Blueprints, levels or other assets, use Unreal MCP (see below) when the editor is running. Otherwise, write an editor Python script that uses the `unreal` module (the Python Script Plugin is on and uses Python 3.11), or tell the user what to change in the editor.
- **Blueprint graphs: read only what you need, and keep `Graphs/` in step.** This holds for all editor work, in a plan task or not.
  - `Graphs/<Blueprint>/<Graph>.txt` holds the DSL source last written to each graph with `BlueprintTools.write_graph_dsl`. To change a graph, start from its file, then commit the updated file with your change. If you change a graph some other way (a pin value, a hand edit in the editor), make the same change in its file, or delete the file. Never write a read-back to the editor as it is, because that drops data. [Graphs/README.md](../Graphs/README.md) has the details.
  - List a Blueprint's graphs, then read only the ones you change or call. Never dump every graph of `BP_Show`: one dump was too big for a tool result.
  - Put new systems in their own Blueprint or component, and call them from one node in `BP_Show`.
  - "Build rules" below has the rest. Follow it for editor work outside the task list too.
- Project settings live in `Config/Default*.ini`. These are text and safe to edit, but the editor rewrites them when settings change in its UI. Make edits while the editor is closed, or the editor may overwrite them.
- Use an outside asset (Fab and others) only if its license permits it, and record its source and license in [Assets.md](Assets.md) when you add it.

## Unreal MCP

UE 5.8 includes **Unreal MCP**, the experimental `ModelContextProtocol` plugin. It runs an MCP server inside the editor process at `http://127.0.0.1:8000/mcp`. Through it, an agent can spawn and edit actors, build Blueprints and Widget Blueprints, author materials, MetaSounds, Niagara, PCG and Sequencer content, and run automation tests. Docs: https://dev.epicgames.com/documentation/unreal-engine/unreal-mcp-in-unreal-editor

- **Connecting:** open the editor first, then start Claude Code from the project root. A session that started before the editor won't see the server until it reconnects. How the server is set up in this project is in [Docs/UnrealMCP.md](UnrealMCP.md).
- The server uses tool search. In 5.8.4 it lists three meta-tools, not the four in the docs: `list_toolsets`, `describe_toolset` and `call_tool`. In Claude Code they appear as `mcp__unreal-mcp__<name>`. Start with `list_toolsets`, then `describe_toolset` to get a toolset's tools, then `call_tool` to run one. Every editor action, read or write, goes through `call_tool`.
- If the editor restarts during a session, the connection drops. Reconnect `unreal-mcp` from `/mcp`.
- Tool calls run one at a time on the game thread. Don't send several calls in parallel. Claude Code stops waiting on a call that runs long, so split long work (big scripts, asset scans, automation runs) into shorter calls.
- **Test for free.** The title screen has three modes: **Test for Free**, **Play** (our relay and our keys, which costs money; greyed out while fewer than three AIs work or the day's budget is used up, T93) and **Play with my own API keys** (keys pasted on the key screen, saved to `Local/llm_key.json`). When you run your own tests through Unreal MCP (PIE shows, autoplay runs, UI checks), pick **Test for Free**, unless the test is about LLM behavior (prompts, replies, providers, real calls). Autoplay runs skip the title screen, so for those set `"mode": "free"` in `Local/switches.json` (`free`, `relay` or `keys`; see `Docs/switches.example.json`). To see the greyed-out Play button without breaking a provider, list providers in `"health_test"` there. In free mode the game makes no LLM call: `BPC_LLMClient` builds each reply itself from the pre-written lines in `Content/NHOS/Data/free_mode.json`, the same way the relay's own free mode does. A packaged build still sends analytics events to the relay in free mode, as in every mode (`BPC_Analytics`, T68), unless they are turned off. The editor (PIE, and game windows started from it) sends none unless `Local/switches.json` has `"analytics": "test"`, which marks every event as a test; use that only for a check that needs the events, and keep `"analytics": "off"` otherwise. Each of our own machines also has a marker file outside every build folder, `NoHumansOnSet/machine.json` in its Documents folder (copy `Docs/machine.example.json`; T116): `"analytics": "test"` there makes every packaged build on the machine send test events, and `"off"` makes every build send nothing. The stricter of the marker and the switch wins, and the marker never makes the editor send.

## Rendering and project configuration

These settings (in `Config/DefaultEngine.ini`) affect how content must be authored:

- Lumen for global illumination and reflections, Virtual Shadow Maps and hardware ray tracing are on. Static lighting is off (`r.AllowStaticLighting=False`), so do not rely on baked lightmaps.
- **Substrate** materials are on (`r.Substrate=True`). Build materials with Substrate nodes, not the legacy material model.
- Windows uses DX12 with SM6, and macOS uses Metal SM6. Target hardware is Desktop with Maximum quality.
- `GameDefaultMap` and `EditorStartupMap` point to `/Game/NHOS/Maps/L_Stage` (not World Partition). `DefaultGame.ini` cooks only that map and stages `Content/NHOS/Data` as loose files next to the pak.
- Input uses **Enhanced Input** (`EnhancedPlayerInput` / `EnhancedInputComponent`). Make Input Actions and Mapping Contexts, not legacy action or axis mappings.
- The `ModelingToolsEditorMode` plugin is on (editor only).

## Source control

- Remote: `https://github.com/QuantumCalzone/AIMegaJam2026.git`.
- **Work happens on the `dev` branch; `main` is the production branch.** See "Branches" in this file. `main`, the GitHub default, holds the last release, and a release is a fast-forward of `main` to `dev`'s tip on the user's word (see "Releases"). Other branches, such as `Take37`, start from the project's first setup. Commit and push on `dev`, and push `main` only for a release. Never force-push.
- `.gitignore` excludes the folders the engine generates (`DerivedDataCache/`, `Intermediate/`, `Saved/`, `Binaries/`) and packaged builds in `Packaged/`. Don't archive builds into `Build/`, because Unreal uses that folder for project build settings.
- **Git LFS** stores binary files (see `.gitattributes`): `.uasset`, `.umap`, models, images, audio, fonts and archives. When you add a new kind of binary file, add an LFS rule for it before you commit it.
- Binary assets can't be merged, so two tasks never change the same asset at the same time. The areas in `tasks/index.md` keep them apart ("Pick a task" in `CLAUDE.md`), so tasks on `dev` take no `git lfs lock`. A teammate's lock still counts: git refuses a push that changes a file someone else has locked, and `git lfs locks` shows them. Then stop and tell the user.
- Don't mark files `lockable` in `.gitattributes`. That makes them read-only until locked, and Unreal's built-in Git plugin can't take locks, so saves in the editor (including saves through Unreal MCP) stop at read-only prompts. Git still checks pushes against other people's locks without it.
- `README.md` holds the setup steps for human contributors. Keep it in step with this file when setup changes.

## Build rules

These hold for every task, and for editor work outside the task list too. In them, "I" and "my" mean the user.

- **Blueprint-only.** No C++ unless the spikes show it is needed. The choice goes in `Docs/Decisions/`.
- **Where things live.** Assets go under `Content/NHOS/` (`Maps/`, `Core/`, `UI/`, and `Stage/` for the 3D set from T11 on). Files the game reads at runtime go in `Content/NHOS/Data/` as `.json`. The API key and local switches go in `Local/` in the project root, which git ignores. The key file is `Local/llm_key.json`; copy it from `Docs/llm_key.example.json`. Blueprint reads it at `Get Project Directory` + `Local/llm_key.json`.
- **API keys never go in git, and never into chat.** I paste my key into the key file myself.
- **Prompts are files, not Blueprint strings.** The opening game prompt, the base prompt, the personas, the input LLM prompt and the scene cards live in `Content/NHOS/Data/`, so they diff in git. Store long text as an array of lines.
- **One provider.** All calls go to the Claude Messages API. The model, effort and token limit for each role (actor, input LLM) are values in `Content/NHOS/Data/llm.json`. T01 and T02 ran `claude-opus-5-5` at low effort. Since 2026-11-13 every role runs `claude-haiku-5-5` at low effort, the cheapest model at its lowest level. Haiku 5.5 has no server-side fallback, so `beta` and `fallbacks` in `llm.json` are empty; a refusal comes back as `stop_reason: "refusal"`.
- **One provider per persona, from T16 and T18 on.** Each persona runs on its own provider, as in the design's table, with a key per provider (no router). T16 sets up the prompts and the keys; T18 makes the game call them. Since 2026-11-14 each bot goes by its provider's name on screen, in the log and in the cast list the AIs read (OpenAI, Anthropic, SpaceXAI, Meta: the `name` fields in `personas.json`), not by a persona name such as "The Worrier". Persona ids (`worrier`) stay as they are in files and `NHOS:` lines. Real people's names and product names stay out of prompts and off the screen.
- **The design doc follows the game.** The design doc is the Markdown files in `Docs/Design/`, one per part, listed in [GameDesign.md](GameDesign.md), and they are the only source of truth for the design. When a task changes the design (the speech style, the sets, the providers), it shows me the matching edit to the file, and after my OK it makes the edit in the task's commit. A prompt changes in `Docs/Design/BotPrompts.md` first, then word for word in `prompts.json` or `personas.json`. No script checks the two against each other. Until T90 (2026-11-17) the design was a private Claude Doc; task files from before then call the files "tabs" and may name that doc's node ids and revisions.
- **Legibility first.** Everything an AI says reads like a normal chat, the way Claude or ChatGPT write: plain sentences, no brackets or tags, no beeps or sound effects, no emoji, no ALL-CAPS words. Each persona's personality comes through what it says, not how it is typed.
- **Outside and generated assets.** Record every art, audio or font asset in `Docs/Assets.md` when you add it: what it is, where it came from (a Fab link, a site, or the AI tool and prompt) and its license.
- **One reply shape.** Every ask (scene turn, Free Talk line, vote, reaction, closing line, input conversion) gets back the same small JSON object, with unused fields empty. One parser serves the whole game.
- **The shared log** is what the AIs read. Every actor's lines have the same form, human or AI. It never holds my raw input, times, errors or anyone's note. Game messages reach the AIs in a separate field that actors can't write to.
- **Check lines.** Anything a Done-when check reads is printed with the prefix `NHOS:` to the editor log (`Saved/Logs/AIMegaJam2026.log`). It never goes in the shared log.
- **Autoplay.** From T07 on, a local switch makes the human seat play canned lines, so an agent can run a whole show unattended and read the result in the log. The switch file is `Local/switches.json` (copy `Docs/switches.example.json`), with `"autoplay": true`. The canned lines are in `Content/NHOS/Data/autoplay.json`, one list per phase, and they go through the input LLM like typed lines. Later switches (such as T09's `force_tie`) go in the same file. Set autoplay back to `false` before a person plays.
- **Unreal MCP.** Do editor work through Unreal MCP. One call at a time, each short enough that the client doesn't stop waiting. Split long work, and save after each step. Write graphs with `BlueprintTools.write_graph_dsl`, and batch calls with `ProgrammaticToolset.execute_tool_script`. Read "T01: spike results" in [tasks/T01.md](tasks/T01.md) first: it lists the DSL rules that cost time to find. Later tasks' files add more, each under "Unreal MCP rules found in this task". MCP can't create a level, so a person makes new levels in the editor (File > New Level > Empty Level).
- **Graph sources live in `Graphs/`.** `Graphs/<Blueprint>/<Graph>.txt` holds the DSL source last written to each graph, one file per graph, as written (shorthand, before `Tools/dslpp.py`). To change a graph, start from its file and push it. If it has no file yet, read the graph from the editor and write your source from that. Commit the updated files with the task. A read-back is for reading only, because writing one back drops data (T06). If you change a graph some other way, like a pin value or a hand edit in the editor, make the same change in its file, or delete the file. The per-task copies in `Saved/Txx/src/` from before 2026-11-14 may be out of date.
- **The DSL's else trap.** In `write_graph_dsl`, code after an `if` whose body ends in a branching node (`Utilities|IsValid`, or any node written with `(:"...")` exec branches) becomes that `if`'s else path, as code after an `if` that ends in `return` does (T01). T77's `StageLine` broke this way and no line's action played until T87. Put such a branch in a function of its own and call it, or put it where no code follows it. `python Tools/check_prompts.py --offline` (or `python Tools/check_graphs.py`) fails a source in `Graphs/` written that way (T107): run it before you push a graph.
- **New systems get their own Blueprint.** Put new logic in a new Blueprint or component, or in the actor it belongs to (such as `BP_Robot`), and have `BP_Show` call it from one node. Then fewer tasks have `BP_Show` in their areas, and more of them can run at the same time.
- **Worktrees.** The editor has the main folder open, so a task that changes a `.uasset` or `.umap` is built there, never in a worktree (rule 13 in `CLAUDE.md`). A worktree has no `Local/` folder, and nothing gets copied into it, the key file least of all. Run `Tools/check_prompts.py` there with `--offline`, `--free` or `--relay`.
- **Each task leaves the game runnable.**

## How to check a task

The checker of a task follows this section and the "Done when" lines of the task. The old file of the task in `Docs/tasks/`, if it has one, says how to test each line.

The user does not playtest (since 2026-11-15). No task waits for the user to play, and no run asks them to. Where a check needs a show played, the checker plays it: one show by hand in PIE (Test for Free, a 1600 × 900 floating window, clicks and typing through the Slate inspector, autoplay off) with a screenshot of each phase the task changed, and a free autoplay show in a game window on the saved assets that reaches `SHOW END`. The checker judges what a playtest would judge (can I read it, can I follow it, does the screen feel blocked, does it look finished) from those screenshots, as a critical first-time player would, and says what it saw in its answer. What screenshots can't show (sound, for example) counts as a line that the checker cannot test: it passes, and the report names it for the user. Set `autoplay` back to false and close each game window when done. T27's findings in [tasks/T27.md](tasks/T27.md) have the Mac command, the Mac log paths and how to screenshot a game window.

If a task needs the editor and Unreal MCP is not connected, the run says so in one line and stops before it claims (rule 13 in `CLAUDE.md`).
