# Screenshots of a PIE show from editor Python

Before a build or a check takes screenshots in Play-In-Editor through Unreal MCP. Run the script with `py "<file>"` in the status bar's `Cmd` box (SlateInspector `Click` and `Type` with `submit`), and drive it on Slate post-tick callbacks.

- `HighResShot 1600x900 filename=<absolute path>` saves where you say, but drops a request while one is still saving: wait for the file before you move the camera or take the next.
- The editor slows its ticks in the background. Turn that off: `unreal.find_object(None, "/Script/UnrealEd.Default__EditorPerformanceSettings")`, property `bThrottleCPUWhenNotForeground`.
- Find the robots in the PIE world by class name (`BP_Robot_C`): `get_all_actors_of_class` with the loaded Blueprint class found none.
- `set_editor_property` refuses a Blueprint variable on a placed actor ("cannot be edited on instances"); `call_method` runs its functions, and reading works.
- `shot showui` run on the PIE world (`unreal.SystemLibrary.execute_console_command(world, ...)`) saves the PIE window with its UI to `Saved/Screenshots/WindowsEditor/` (T132). If the shots come out black, it saved the level editor's viewport: put another editor tab in front while PIE is stopped (T134's check).
- Slate inspector clicks reach the title screen's buttons only. In the show, call the game from Python: `BP_Show.StartFromPrep`, or set `WBP_Stage`'s `InputBox` text and call `SubmitInput` (empty passes, `#vote <i>` picks ballot i) (T132).
- To run the script while the PIE window is in front: `Windows` select index 0, `Click` the `Cmd` textbox, then `Type` with `submit` (a `Type` alone returned false). A Python generator stepped once per tick makes a whole show one script (T133).
- Wait on what the screen shows (`WBP_Stage.LastCanType`, `LastTurn`, `BannerNow`, a widget's visibility), not on `BP_Show.HumanSent`: in Test for Free the logic runs on within the same frame (T133).
- `Widget.get_cached_geometry()` reads empty in Python (sizes 0); `get_desired_size()` works.
- The robots read `costumes.json` once: restart PIE after you change it. Close-ups: move the view target camera in the PIE world (no change on disk), then set its transform back.
- The title's screens from Python: `unreal.WidgetLibrary.get_all_widgets_of_class(world, unreal.UserWidget, False)`, filtered by class name and `is_in_viewport()` (a closed widget stays in memory). `button.get_editor_property("on_clicked").broadcast()` clicks, and `set_keyboard_focus()` draws the focus ring though the PIE window is not in front; the Slate inspector's `PressKey` then goes to that widget (T134).

- Delete if: Unreal MCP gets its own PIE screenshot and camera tools.
- Last confirmed useful: 2026-12-10
