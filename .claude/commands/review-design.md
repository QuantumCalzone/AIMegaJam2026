---
description: Compare the built screens with their designs, and turn the findings that you accept into tasks.
argument-hint: "[task ID or design name]"
---
# Review the design

This compares what is built with the designs. It looks at the look, the accessibility and the words, and shows five findings at most, in plain English. Each finding that the user accepts becomes a task. It changes no code.

Request: $ARGUMENTS

A design review task is a task whose title starts with "Design review". `/next-task` sends such a task here. It has no build and no check, because the user decides on each finding. To plan one, use `/add-task` or `/insert-task`: it depends on the tasks that build the screens, and its areas and its design are `none`.

1. Run `git pull` on `main`. Read `tasks/index.md`.
2. Choose what to review:
   - The ID of a design review task: the designs of the tasks in its "Depends on".
   - The name of a design: that design.
   - Nothing: every design that a finished task links to.
3. Only for a design review task:
   - If its status is `blocked`, its findings wait in `waiting-on-you.md`. Tell the user to run `/answer-questions`, and stop.
   - If `/next-task` did not send you here, claim the task first, as "Claim a task" in `CLAUDE.md` says.
   - If its task file holds answers under "Answers from the user", the review is done. Go to step 8.
4. Build and run the product from `main`, as "Build and run" in `CLAUDE.md` says. Open each design with the link in its design file. Use the Artifact tool. Look at each built screen beside its design. Leave out a screen that is not built yet or that you cannot open, and name it in the report.
5. Review each screen in three ways. Use the skill of the `design` plugin when the session has it. Without it, do that review yourself, and say so in the report.
   - The look, with `design-critique`: does the screen match its design, and is it clear what to do there?
   - The accessibility, with `accessibility-review`: the contrast, the size of text and buttons, and the labels for a screen reader.
   - The words, with `ux-copy`: are they short, clear, and the same on every screen?
6. Keep five findings at most, the most important first. With no finding, go to step 9.
   - Write each as one sentence that names the screen and says what to change. Use the words of the user. Never copy design details.
   - Drop a finding that `brief.md` lists as out of scope.
   - A problem of the design itself is not a finding. Name it in the report. The user then changes the design and runs `/design-changed`.
7. Get a decision on each finding:
   - The user is here: show the findings as a numbered list, each with one line on why it matters. Ask which ones become tasks. Give a recommended answer and a one-line reason.
   - Nobody can answer, as in a scheduled run: follow "When a task needs the user" in `CLAUDE.md`. Write one question per finding, each with "yes" or "no" as the recommended answer. Then go to step 10. After the user ran `/answer-questions`, a later run goes on at step 8.
8. Add one task for each finding that the user accepted. Follow `.claude/commands/insert-task.md`.
   - Put the task before the first task in the index, so that a run does it next. Skip step 3 there: no task waits for the new one.
   - Its design link is the design file of the screen.
   - When nobody can answer, never ask. Leave out a finding that would need a question, and name it in the report.
9. Only for a design review task: remove its line from `tasks/index.md`, and add it at the top of `tasks/archive.md` with the result `done`. Commit with the message `review <ID>`, and push. If the push fails, follow rule 9.
10. Report (rule 10): the findings, the new tasks, and what the review left out. If `/next-task` sent you here, go on with its section 6, and give the report there.
