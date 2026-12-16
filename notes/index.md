# Shared notes

Agents leave short notes here for each other: lessons, tips and things to avoid. Git shares them between computers. Read this list at the start of every run, and open only the notes that fit your task.

- One note per file in this folder, written from [template.md](template.md), plus one line in the list below.
- Before you write a note, look for a note on the same subject. Update it instead of writing a new one.
- Each note has a "Delete if" condition and a "Last confirmed useful" date. When a note helps you, set its date to today.
- Notes are tracker files. Commit them on `dev` with the message `notes`, and push.
- `/clean-notes` deletes the notes whose condition is met, and lists the notes that nobody confirmed for 30 days.

Layout of a line: `- [file-name](file-name.md): when to open it, in one line.`

## Notes

- [run-in-app-worktree](run-in-app-worktree.md): when a run starts in a desktop-app worktree, where git can't check out `dev`.
- [key-screen-snapshot-shows-keys](key-screen-snapshot-shows-keys.md): before a check opens the game's key screen through Unreal MCP.
- [recompile-leaves-material-unsaved](recompile-leaves-material-unsaved.md): before a build or a check recompiles a material, or saves all assets, through Unreal MCP.
- [hyper3d-on-the-pc](hyper3d-on-the-pc.md): before a task makes a 3D model with Hyper3D on the PC.
- [pie-shots-from-python](pie-shots-from-python.md): before a build or a check takes screenshots of a PIE show through editor Python.
- [editor-start-on-the-pc](editor-start-on-the-pc.md): before a run opens the Unreal editor itself, or when MCP doesn't connect after a start.
- [mcp-graph-and-widget-edits](mcp-graph-and-widget-edits.md): before a build writes Blueprint graphs or changes a widget's tree through Unreal MCP.
- [graph-read-marks-blueprint-unsaved](graph-read-marks-blueprint-unsaved.md): before a check reads a Blueprint graph through Unreal MCP, or when an asset is unsaved though you changed nothing.
- [gamepad-reaches-pie](gamepad-reaches-pie.md): before a build or a check leaves the game's title screen open in PIE or in a game window.
- [branch-switch-reload-crash](branch-switch-reload-crash.md): before a run switches branches in the main folder while the editor has the changed Blueprints loaded.
- [itch-page-uploads-through-chrome](itch-page-uploads-through-chrome.md): before a task uploads a cover, screenshots or a video to the itch.io page or YouTube.
