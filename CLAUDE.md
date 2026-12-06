# No Humans On Set: rules for agents

Agents build this product one small task at a time. The user cannot read code, and reviews the work through the plain-English files listed here. This file holds the rules, how to pick and claim a task, and where everything is.

## Where things are

Read the two indexes at the start of every run, after you pull. Open any other file only when your task needs it.

- `tasks/index.md`: index. One line per open task.
- `notes/index.md`: index. One line per shared note.
- `tasks/<ID>.md`: one file per task. Open only your own task.
- `tasks/archive.md`: one line per finished task.
- `designs/`: one file per screen or element, with the link to its design in Claude Design.
- `brief.md`: what the product is, who it is for, what it is built with, and what is out of scope. Only the user changes it.
- `waiting-on-you.md`: the open questions for the user.
- `.claude/commands/` and `.claude/run-modes/`: the steps of each slash command, and extra ways to run. Open one only when you are sent there.

The tracker files are `tasks/`, `designs/`, `notes/`, `brief.md` and `waiting-on-you.md`. Everything else is code.

## Rules

1. One fact lives in one place. Link to it. Never copy it.
2. Write for the user: plain English, a summary of 2 to 3 sentences at the top of every document, and cut rather than add. A task file stays under 20 lines, a note under 20 lines, and this file under 80.
3. One task fits in one session and becomes one commit on `dev`.
4. Tracker changes go straight to `dev`. Code goes on the branch `task/<ID>` and reaches `dev` as one squashed commit, only after the check passes. Never change tracker files on a task branch.
5. Never force-push.
6. Never mark your own work done. A separate agent checks it against the "Done when" lines of the task.
7. Add, insert, change or reorder a task only through its slash command.
8. Never guess when a task needs the user. Follow "When a task needs the user".
9. If a push to `dev` fails, run `git fetch` and `git reset --hard origin/dev`, make your change again, and push again. Never fix a tracker conflict by hand.
10. End every run with a report of under 10 lines: what changed, what was decided, and what the user should look at.
11. Keep the tracker files outside `Content/`, `Source/`, `Config/` and `Plugins/`, and out of the packaging settings.
12. API keys never go into git, and never into the chat. Before you zip or upload a build, run the secrets check in `Docs/Working.md`.
13. A task that changes a `.uasset` or `.umap` needs the Unreal editor open and Unreal MCP connected. Build it in the main folder, never in a worktree. If the editor is not connected, say so in one line and stop before you claim.
14. A task file may name the computer that it needs, the Mac or the PC. On the other computer, leave that task and pick the next one.
15. When the user is here and must decide, ask with the multiple-choice question tool: one question per call, your recommendation first.
16. The working branch is `dev`. `main` holds the last release. Never push `main`, except for a release that the user asks for in chat ("Releases" in `Docs/Working.md`).

## Pick a task

The statuses are explained at the top of `tasks/index.md`. A task can start when all of these are true:

- Its status is `todo` or `needs rework`, or its claim is older than the claim timeout.
- Every task in its "Depends on" is finished. A finished task is no longer in the index.
- Its areas do not overlap the areas of a task that has a live claim.

Take the task with the lowest priority number. One case comes before that: a task in `checking` whose claim is empty or timed out. Check it. Do not build it again.

## Claim a task

1. In the index line of the task, set the status to `in progress` and the claim to your name and the UTC time. Your name is the name of this computer. Example: `studio 2026-11-17 14:05`.
2. Commit only `tasks/index.md` with the message `claim <ID>`, and push at once.
3. If the push fails, your claim does not count. Follow rule 9, then pick again from the fresh index.

Git is the only coordination. Computers never talk to each other directly.

## When a task needs the user

1. Commit your work on the task branch first, if there is any. Then on `dev`, set the status of the task to `blocked` and empty its claim.
2. Add the question to `waiting-on-you.md`, in the layout that the file shows.
3. Commit with the message `block <ID>`, and push. Push the task branch too when it holds work.
4. Stop work on that task.

## Settings

- Claim timeout: 2 hours
- Parallel runs: off
- Dispatcher: off

## Project

- Remote: https://github.com/QuantumCalzone/AIMegaJam2026.git
- Made with: vibe-code-setup 14.0, on 2026-12-05
- Build and run: read [Docs/Working.md](Docs/Working.md) before you build or check. It has the engine, the commands, how to change assets, Unreal MCP, the build rules and how to check a task.
