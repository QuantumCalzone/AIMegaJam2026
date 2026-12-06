---
description: Add a new task before or after another task.
argument-hint: "<what the task should do> before|after <ID>"
---
# Insert a task

This adds one new task at a chosen place in the list. It works like `/add-task`. Only the priority differs, so no ID changes.

Request: $ARGUMENTS

1. Follow steps 1 to 6 of `.claude/commands/add-task.md`.
2. Choose the priority: a free number between the priorities of the two neighbors. If no number is free, give the open tasks after it new priorities in steps of 10, in the same order.
3. Ask the user if the tasks after the new one must wait for it. Give a recommended answer and a one-line reason. If they must, add the new ID to their "Depends on".
4. Add the index line as in step 7 of `add-task.md`, with the priority from step 2.
5. Commit with the message `insert <ID>`, and push.
6. Report: show the new task with the task before it and the task after it.
