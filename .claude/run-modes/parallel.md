# Parallel runs

This is used when a person runs `/next-task` in chat and `CLAUDE.md` says "Parallel runs: on". It takes every task that can start and builds them at the same time, each worker agent in its own git worktree. You are the lead: you claim, start the workers, merge, and report.

The section names below are the sections of `.claude/commands/next-task.md`.

1. Do "1. Sync".
2. Pick the batch. Use "Pick a task" in `CLAUDE.md`, but take every task that can start, lowest priority number first. Skip a task whose areas overlap a task that is already in the batch. Leave design review tasks out of the batch. If only design review tasks can start, claim the first one, follow `.claude/commands/review-design.md` with its ID, and go to step 8.
3. Claim the whole batch in one commit with the message `claim <IDs>`, and push. Give each claim your name with a number. Example: `studio-1`, `studio-2`. If the push fails, follow "Claim a task" and pick the batch again.
4. Start one worker agent per task, all at the same time. Each worker gets its own git worktree on the branch `task/<ID>`.
5. Tell each worker its task ID, and to do "3. Build". It tells you the design version that it built against. A worker changes nothing on `main` and no tracker file. A worker that needs the user stops and tells you. You then block the task.
6. When a worker is done, do "4. Check" for its task in its worktree. The checker is never the worker that built the task. Checks may run at the same time.
7. Do "5. Finish" for one task at a time. Never run two merges at the same time. Remove the worktree of a task before you delete its branch.
8. Do "6. Notes and report" once, for the whole batch. Its clean-up step removes the worktrees that are left.
9. Do not start a second batch. The user asks again.
