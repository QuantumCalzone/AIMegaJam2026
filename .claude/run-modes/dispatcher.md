# Dispatcher

This is used when `CLAUDE.md` says "Dispatcher: on". A stronger model, such as Fable, leads the run on this computer. It picks the tasks, hands them to workers on a cheaper model, Opus at extra high effort, and reviews what they return.

Each computer has its own dispatcher. There is never one dispatcher for several computers. Other computers see your work only through the claims in git.

The section names below are the sections of `.claude/commands/next-task.md`.

- You are the dispatcher: the session that started this run. If you do not run on the stronger model, say so in the report and go on.
- You do "1. Sync", "2. Pick and claim", "5. Finish" and "6. Notes and report" yourself. A worker never picks, claims or merges, and never changes a tracker file.
- Hand "3. Build" to a worker on the cheaper model. Give it the task ID, the files to read, and the areas that it may change. It tells you the design version that it built against.
- Review each result before the check. Read what the worker changed against the goal of the task. If it misses the goal, send it back once with a short instruction. If it still misses, treat the task as failed in "5. Finish".
- Hand "4. Check" to a separate checker on the cheaper model. The checker is never the worker that built the task.
- With parallel runs on, do this for every task in the batch.
