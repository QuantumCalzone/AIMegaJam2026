# Screenshots of a PIE show from editor Python

Before a build or a check takes screenshots in Play-In-Editor through Unreal MCP. Run the script with `py "<file>"` in the status bar's `Cmd` box (SlateInspector `Click` and `Type` with `submit`), and drive it on Slate post-tick callbacks.

- `HighResShot 1600x900 filename=<absolute path>` saves where you say, but drops a request while one is still saving: wait for the file before you move the camera or take the next.
- The editor slows its ticks in the background. Turn that off: `unreal.find_object(None, "/Script/UnrealEd.Default__EditorPerformanceSettings")`, property `bThrottleCPUWhenNotForeground`.
- Find the robots in the PIE world by class name (`BP_Robot_C`): `get_all_actors_of_class` with the loaded Blueprint class found none.
- `set_editor_property` refuses a Blueprint variable on a placed actor ("cannot be edited on instances"); `call_method` runs its functions, and reading works.
- The robots read `costumes.json` once: restart PIE after you change it. Close-ups: move the view target camera in the PIE world (no change on disk), then set its transform back.

- Delete if: Unreal MCP gets its own PIE screenshot and camera tools.
- Last confirmed useful: 2026-12-07
