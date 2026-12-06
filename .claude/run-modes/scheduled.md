# Scheduled run

These are the rules for a run that a schedule starts, for example every hour, when nobody is watching. The run first checks if any task can start, and when none can, it only cleans up and stops. Otherwise it does one task.

## Prompt to paste

Paste this as the prompt of a Claude scheduled task that runs every hour in the project folder:

```
This is a scheduled run. Follow .claude/run-modes/scheduled.md.
```

## Steps

1. Check first. Run `git fetch`, and read the index with `git show origin/main:tasks/index.md`. Do not switch branches. Read nothing else.
2. If a task has a claim that starts with the name of this computer and is younger than the claim timeout, another run works in this folder. Stop now. Change nothing, commit nothing, and reply with one line.
3. If no task can start by "Pick a task" in `CLAUDE.md`, every open task is blocked, waiting on another task, or claimed. Follow `.claude/commands/clean-up.md`, change nothing else, and stop. Reply with one line. Example: `Nothing to do: 2 blocked, 3 waiting on other tasks.`
4. Otherwise follow `.claude/commands/next-task.md` for one task. Do not use parallel runs.
5. Never ask a question, and never wait for an answer. When a task needs the user, follow "When a task needs the user" in `CLAUDE.md`.
6. Use no other slash command, except where `next-task.md` sends you.
