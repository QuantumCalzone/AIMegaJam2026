---
description: Add a new task at the end of the list.
argument-hint: "<what the task should do>"
---
# Add a task

This adds one new task: a line in the index and a task file, in one commit. The new task goes to the end of the list. To put it at a certain place, use `/insert-task`.

Request: $ARGUMENTS

1. Run `git pull` on `main`. Read `tasks/index.md`.
2. Compare the request with `brief.md`. If the brief lists it as out of scope, say so, and ask the user before you go on.
3. If the goal or the "Done when" lines are unclear, ask one question at a time. Give a recommended answer and a one-line reason with each.
4. Check the size. A task must fit in one session. If it needs more than four "Done when" lines, split it into several tasks, and show the user the split first.
5. Take the ID from "Next free ID" in the index, and raise that line by one.
6. Write `tasks/<ID>.md` from `tasks/template.md`:
   - Goal: 2 to 3 plain sentences. Say what the user can do after this task, and why it matters.
   - Design: a link to the file in `designs/` for the screen or element, or `none`. Never copy design details into the task.
   - Done when: four lines at most. Each line is something that the user can check by using the product. Example: "The player can jump and land on platforms."
7. Add the index line: the status `todo`, a priority 10 above the highest in the index, the IDs of the tasks whose result it needs, the areas it will change, and an empty claim.
8. Commit with the message `add <ID>`, and push.
9. Report: show the new index line and the "Done when" lines.
