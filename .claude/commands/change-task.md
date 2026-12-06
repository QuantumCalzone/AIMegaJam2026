---
description: Change or cancel a task.
argument-hint: "<ID> <what to change>"
---
# Change a task

This changes one task and keeps the index, the task file and the dependencies of other tasks in step, in one commit. What it may do depends on the status of the task. To move a task, use `/reorder-task`.

Request: $ARGUMENTS

1. Run `git pull` on `main`. Read `tasks/index.md` and find the task.
2. Act by its status:
   - `todo`, `blocked` or `needs rework`: change it.
   - `in progress` or `checking`: do not change it. Tell the user who holds it and since when. Stop.
   - Finished: never change it. Offer a new task that corrects or extends it, with `/add-task`. Stop.
3. Make each change where the fact lives. The title, the dependencies and the areas are in the index line. The goal, the design link and the "Done when" lines are in the task file. The rules for the task file are in step 6 of `.claude/commands/add-task.md`.
4. To cancel the task: tell the user which tasks depend on it, and ask what they should do. Then move its line to the top of `tasks/archive.md` with the result `cancelled`, remove its ID from the "Depends on" of other tasks, remove its questions from `waiting-on-you.md`, and delete its task branch, here and on the remote, if one exists.
5. Check the dependencies: every ID in a "Depends on" exists, and no task waits for itself through other tasks.
6. Commit with the message `change <ID>`, and push.
7. Report: say what the task was before and what it is now.
