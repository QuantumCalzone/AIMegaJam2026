---
description: Record that a design changed, and find finished work that was built on the old version.
argument-hint: "<design name> [what changed]"
---
# Design changed

Run this after you change a design in Claude Design, or to add a new design. It raises the version in the design's file, and lists the finished tasks that were built against an older version. Open tasks need no edits, because they link to the design file.

Request: $ARGUMENTS

1. Run `git pull` on `main`. Find the file of the design in `designs/`. If it is not clear which one, list the files and ask.
2. A new design has no file yet. Write one from `designs/template.md`: 2 to 3 plain sentences on what it shows and what the user does there, the link, the artboard, and `Version: 1`. Commit with the message `design <name>`, push, report, and stop.
3. If the user did not say what changed, ask for one line.
4. In the design file, raise the version by one, and set "Last change" to today and that line. Change the description only if the design now shows or does something else. Never copy colors, sizes or other details. They live in Claude Design only.
5. Commit with the message `design <name> v<version>`, and push. Agents that work now see the new version.
6. Find the finished tasks that were built on an older version. Search `tasks/` for the name of the design file. For each task file that is not in the index, read "Built against design version". Keep the tasks with a lower version. Skip a task that was never built, and a task that names a rework task there.
7. Show the user that list: ID, title and the version it was built against. Ask if you should add rework tasks. Give a recommended answer and a one-line reason.
8. For each yes, add a task with the steps of `.claude/commands/add-task.md`. Its goal: bring what that task built in line with the new version. Its design link: this design file. In the same commit, add `, reworked by <new ID>` to "Built against design version" in the file of the old task.
9. Report. Name the tasks that are `in progress` or `checking` and link to this design. Their run sends them to `needs rework` by itself.
