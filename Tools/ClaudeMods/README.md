# Claude Code mods

Mods for Claude Code that help us run this project. A mod changes Claude Code's own interface. These don't touch the game and aren't part of the build.

Mods are an early-access feature of Claude Code. These were made with Claude Code 2.1.325.

## task-list

A pane beside the chat that shows the tasks in [tasks/index.md](../../tasks/index.md) and [tasks/archive.md](../../tasks/archive.md):

- **Open tasks:** every task in the index, in the order of its priority number (the lowest first), each with its status: to do, in progress, checking, blocked or needs rework. A blocked task says that it waits on you, with its question from [waiting-on-you.md](../../waiting-on-you.md). A claimed task names the computer in its claim, or says that the claim timed out once it is older than the claim timeout in `CLAUDE.md`. A task whose "Depends on" names tasks that are still open says `waits for` and their IDs. The Code sessions whose title or name has the task's number (`T18: ...`, `t18-...`) sit under it; click the task or a session to open that session.
- **Done:** one collapsed line under the open tasks. Click it to see the finished tasks of the archive, crossed out, with their dates.

The header counts the open tasks, the taken ones (a claim that has not timed out), the blocked ones and the done ones.

It reads the files as `origin/dev` has them, because tracker changes go straight to `dev` and a folder on a task branch holds an old copy. It reads them again every 20 seconds, from what this computer last fetched. **Refresh** fetches `dev` first; nothing else in the pane fetches, so it never clashes with an agent's own `git fetch`. With no `origin/dev`, it reads the session folder's copy, then the repo folder's. `/task-list` opens the pane again after you close it.

### Set it up

Use one of these. Both load the mod from this folder, so a `git pull` brings its changes.

**A. Load the folder in every session.** Add this to the `env` block of your own `~/.claude/settings.json` (not the project's settings), with the absolute path of this checkout, then start a new session:

```json
{
  "env": {
    "CLAUDE_CODE_PLUGIN_DIRS": "C:/path/to/AIMegaJam2026/Tools/ClaudeMods/task-list"
  }
}
```

If `CLAUDE_CODE_PLUGIN_DIRS` already names a folder, add this one after it in the same value, separated by `;` on Windows or `:` on macOS.

A session picks up changes when it starts. To have a running desktop session reload the mod when its files change, also set `"CLAUDE_CODE_PLUGIN_DIR_WATCH": "1"` there.

**B. Install it from this folder.** In a terminal:

```bash
claude plugin marketplace add "C:/path/to/AIMegaJam2026/Tools/ClaudeMods"
```

```bash
claude plugin install task-list@nhos-mods
```

It is read from this folder, not from a copy, so after a `git pull` run `/reload-plugins` in a session to load the new version.

### Change it

The code is `task-list/hooks/register.tsx`. The test is `task-list/hooks/task-list.test.tsx`; run it, and check the mod, with:

```bash
claude plugin test Tools/ClaudeMods/task-list
```

```bash
claude plugin validate Tools/ClaudeMods/task-list
```

When Claude Code loads the mod, it writes the API types to `task-list/.claude-plugin/types/`, with a `.gitignore` that keeps them out of git.

### Where it opens a session

A click first asks the desktop app to show the session in this window (`ccd_window` `open_session_in`). The app allows that only for sessions this session started, so for any other session the mod opens the session's `claude://` link with the operating system (`start` on Windows, `open` on macOS), which brings it up in the app. In a terminal session without the desktop app, the pane shows the tasks and says the sessions are unavailable.
