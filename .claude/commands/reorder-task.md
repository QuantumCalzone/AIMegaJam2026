---
description: Move a task earlier or later in the list.
argument-hint: "<ID> before|after <ID>, or <ID> first|last"
---
# Reorder a task

This moves a task by changing its priority number in the index. Nothing else changes: no ID and no task file. A task still waits for the tasks it depends on, wherever it sits.

Request: $ARGUMENTS

1. Run `git pull` on `main`. Read `tasks/index.md`.
2. If the task is `in progress` or `checking`, say that a move has no effect now. Stop.
3. Choose the new priority: a free number between the priorities of the two neighbors. For `first`, use a number below the lowest. For `last`, use 10 above the highest. If no number is free, give every open task a new priority in steps of 10, in the new order.
4. If the task now sits before a task that it depends on, tell the user that it still waits for that task.
5. Commit with the message `reorder <ID>`, and push.
6. Report: show the task with the task before it and the task after it.
