# Open tasks

This is the list of every task that is not finished, one line each. Agents read it to pick their work, and the slash commands keep it up to date. Finished tasks move to [archive.md](archive.md), so this list stays small.

Next free ID: T137

- ID: permanent. It never changes and is never used again. It links to the task file, which holds the goal, the design link and the "Done when" lines.
- Status: `todo`, `in progress`, `checking`, `blocked` (it needs the user) or `needs rework` (it failed its check). A `done` task leaves this list.
- Priority: the lowest number goes first. Keep gaps of 10.
- Depends on: the IDs that must be finished first, or `none`.
- Areas: the folders or files that the task changes.
- Claim: who works on the task, and since when in UTC. Empty when nobody does.

| ID | Title | Status | Priority | Depends on | Areas | Claim |
|---|---|---|---|---|---|---|
| [T136](T136.md) | The task pane reads the new task list | in progress | 5 | none | `Tools/ClaudeMods/`, `Docs/Working.md` | CyberPower-GXi 2026-12-06 08:15 |
| [T118](T118.md) | Hide the title's Play stats button | todo | 10 | none | `Content/NHOS/UI/WBP_Title.uasset`, `Content/NHOS/Core/BPC_Analytics.uasset`, `Graphs/WBP_Title/`, `Graphs/BPC_Analytics/`, `Content/NHOS/Data/llm.json`, `Relay/README.md`, `Docs/ItchPage.md`, `Docs/tasks/T118.md` | |
| [T119](T119.md) | The three glow props glow in the packaged game | todo | 20 | none | `Content/NHOS/Stage/Props/`, `Docs/tasks/T119.md` | |
| [T129](T129.md) | New costumes, part 1: concepts for the 8 picked costumes, fitted to every character | todo | 30 | none | `Docs/Art/Costumes/`, `Docs/Design/ArtInspiration.md`, `Docs/Design/Stories.md`, `Docs/tasks/T129.md` | |
| [T122](T122.md) | New costumes, part 2: the 8 new costumes' models, fitted to every character | todo | 40 | T129 | `Content/NHOS/Stage/Costumes/`, `Content/NHOS/Stage/BP_Robot.uasset`, `Graphs/BP_Robot/`, `Content/NHOS/Data/costumes.json`, `Content/NHOS/Data/scenes.json`, `Tools/check_prompts.py`, `Docs/Art/Costumes/`, `Docs/Assets.md`, `Docs/Design/ArtInspiration.md`, `Docs/tasks/T122.md` | |
| [T132](T132.md) | Speech bubbles never overlap | todo | 50 | none | `Content/NHOS/UI/WBP_SpeechBubble.uasset`, `Content/NHOS/Core/BPC_LinePlayer.uasset`, `Content/NHOS/UI/WBP_Stage.uasset`, `Graphs/WBP_SpeechBubble/`, `Graphs/BPC_LinePlayer/`, `Graphs/WBP_Stage/`, `Docs/tasks/T132.md` | |
| [T133](T133.md) | The vote result, a timeout and Scene Prep read clearly | todo | 60 | none | `Content/NHOS/Core/BP_Show.uasset`, `Content/NHOS/UI/WBP_Stage.uasset`, `Content/NHOS/UI/Style/UIStyle.uasset`, `Content/NHOS/Stage/BP_Robot.uasset`, `Content/NHOS/Data/pacing.json`, `Graphs/BP_Show/`, `Graphs/WBP_Stage/`, `Graphs/UIStyle/`, `Graphs/BP_Robot/`, `Docs/Design/ArtInspiration.md`, `Docs/tasks/T133.md` | |
| [T134](T134.md) | A copy pass on the game's strings, and one focus ring in `UIStyle` | todo | 70 | T133 | `Content/NHOS/UI/`, `Content/NHOS/Core/BPC_LLMClient.uasset`, `Content/NHOS/Core/BP_Show.uasset`, `Content/NHOS/Data/stagehand.json`, `Content/NHOS/Data/free_mode.json`, `Graphs/`, `Docs/Design/`, `Docs/tasks/T134.md` | |
| [T135](T135.md) | Accessibility options: a UI scale and an Extra time toggle | todo | 80 | T134 | `Content/NHOS/UI/WBP_Title.uasset`, `Content/NHOS/UI/WBP_Stage.uasset`, `Content/NHOS/Core/BP_Show.uasset`, `Content/NHOS/Core/BPC_Stagehand.uasset`, `Content/NHOS/Data/input.json`, `Graphs/`, `Docs/Design/TurnInput.md`, `Docs/Design/ArtInspiration.md`, `Docs/tasks/T135.md` | |
| [T113](T113.md) | A cover, screenshots and a trailer that make people want to play | todo | 90 | T119, T129, T122, T132, T133, T134, T135 | `Docs/ItchMedia/`, `Docs/ItchPage.md`, `.gitattributes`, `Content/NHOS/Media/`, `Docs/tasks/T113.md` | |
| [T120](T120.md) | The Mac game remembers its keys and its first show | todo | 100 | none | `Content/NHOS/Core/BPC_LLMClient.uasset`, `Content/NHOS/Core/BPC_Stagehand.uasset`, `Graphs/BPC_LLMClient/`, `Graphs/BPC_Stagehand/`, `Docs/Builds.md`, `Docs/ItchPage.md`, `Docs/tasks/T120.md` | |
| [T116](T116.md) | My own machines never count in the play stats | todo | 110 | none | `Content/NHOS/Core/BPC_Analytics.uasset`, `Graphs/BPC_Analytics/`, `Docs/machine.example.json`, `Relay/README.md`, `Docs/Working.md`, `README.md`, `Docs/tasks/T116.md` | |
| [T117](T117.md) | A live dashboard of the prod play stats, on the relay | todo | 120 | none | `Relay/`, `Tools/analytics_report.py`, `Docs/tasks/T117.md` | |
| [T123](T123.md) | The web, part 1: a spike on the full UE 5.9 release | blocked | 130 | none | `Docs/Web/`, `Docs/tasks/` | |
| [T124](T124.md) | The web, part 2: the relay answers the web build (CORS) | todo | 140 | T123 | `Relay/`, `Docs/tasks/T124.md` | |
| [T125](T125.md) | The web, part 3: a mobile look for the stage | todo | 150 | T123 | `Content/NHOS/Maps/L_Stage.umap`, `Content/NHOS/Stage/BP_Robot.uasset`, `Graphs/BP_Robot/`, `Config/`, `Docs/Art/Direction/README.md`, `Docs/tasks/T125.md` | |
| [T126](T126.md) | The web, part 4: fewer triangles on the stage | todo | 160 | T123 | `Content/NHOS/Stage/`, `Content/NHOS/Maps/L_Stage.umap`, `Docs/tasks/T126.md` | |
| [T127](T127.md) | The web, part 5: the game's files and modes in a browser | todo | 170 | T123, T124, T120 | `Content/NHOS/Core/`, `Content/NHOS/UI/WBP_Title.uasset`, `Graphs/`, `Config/DefaultGame.ini`, `Docs/Design/`, `Docs/tasks/T127.md` | |
| [T128](T128.md) | The web, part 6: the web build on itch.io | todo | 180 | T124, T125, T126, T127 | `Docs/Builds.md`, `Docs/ItchPage.md`, `Tools/deploy_itch.py`, `Tools/check_build_secrets.py`, `Content/Python/`, `Docs/tasks/T128.md` | |
