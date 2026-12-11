# Starting the Unreal editor on the PC

Before a run opens the editor itself so that Unreal MCP connects. Start it with the command in `CLAUDE.local.md` (with the project path) in the background. Never use computer use's `open_application` on the editor: it starts a second editor on the last project, which holds the assets' files open, and every save from the main editor then fails ("Failed to move ... to temp directory"). Close a stray editor with a window close, not a kill. If the log stops and MCP doesn't answer, look for a "Restore Packages" dialog: it can open minimized (Win32 `ShowWindow` restores it). Skip Restore unless the autosave holds work a task needs (T132). A cold start can take 20 minutes before MCP answers (2026-12-10): while the log still gets new lines, wait; then load the tools with ToolSearch `unreal-mcp` (T133).

- Delete if: the editor no longer shows startup dialogs, and computer use focuses a running app instead of starting it.
- Last confirmed useful: 2026-12-10
