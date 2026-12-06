---
description: Do the next task that can start, have it checked, and merge it.
argument-hint: "[task ID]"
---
# Next task

This does one task from start to finish: pick, claim, build on a task branch, let a separate agent check it, and merge it into `main` as one commit. It ends with a short report. The rules it uses are in `CLAUDE.md`.

Arguments: $ARGUMENTS. An ID means: do that task, if it can start.

Look at "Settings" in `CLAUDE.md` before you start. With both settings off, read neither file.

- "Parallel runs: on", and a person started this run in chat: follow `.claude/run-modes/parallel.md` in place of sections 2 to 5.
- "Dispatcher: on": also read `.claude/run-modes/dispatcher.md`.

## 1. Sync

1. Run `git fetch`. Read the index with `git show origin/main:tasks/index.md`. Do not switch branches yet.
2. If a task has a claim that starts with the name of this computer and is younger than the claim timeout, another run works in this folder. Stop, change nothing, and say so in one line.
3. If the folder is not clean or not on `main`, an earlier run died here. Save what it left, and name it in the report:
   - On a task branch: commit what is there with the message `rescue <ID>`, push the branch, and switch to `main`.
   - On `main`: run `git stash -u`.
4. Run `git pull`. Read `tasks/index.md` and `notes/index.md`.
5. Follow `.claude/commands/clean-up.md`. It removes what finished runs left on this computer.

## 2. Pick and claim

1. Follow "Pick a task" and "Claim a task" in `CLAUDE.md`.
2. If no task can start, say why in one line (how many are blocked, waiting on other tasks, or claimed) and stop.
3. If you picked a task in `checking`, claim it with the status `checking` and go to section 4.
4. If the title of the task starts with "Design review", follow `.claude/commands/review-design.md` with its ID, in place of sections 3 to 5. Then go to section 6.

## 3. Build

1. Read `tasks/<ID>.md`, the design file that it links to, and the notes whose index line fits the task. Read no other task, design or note.
2. Open the design with the link in the design file. Use the Artifact tool. Remember its version. Build only what the design shows. If you cannot open the design, never build from the description alone. The task needs the user: go to step 5.
3. Create the branch `task/<ID>` from `main`. If `origin/task/<ID>` exists, an earlier run started this task: continue from that branch, merge `main` into it, and read "Last check" and "Answers from the user" in the task file.
4. Build what the goal says. Stay inside the areas of the task.
5. If the task needs the user, follow "When a task needs the user" in `CLAUDE.md`. Then go to section 6.
6. Commit on the task branch and push the branch.

## 4. Check

1. If the status is not `checking` yet, switch to `main`, run `git pull`, and record the build:
   - If the index line no longer shows your claim, another run took the task. Stop and say so.
   - In the index, set the status to `checking` and the time of the claim to now. If the build changed files outside the task's areas, add them to its areas.
   - In the task file, set "Built against design version" to the version that the build used, or to `none`.
   - Commit with the message `check <ID>`, and push.
2. Start a separate agent that has not seen the work. Give it the task ID and the branch, and nothing about how the task was built. If you picked the task in `checking`, you have not seen the work, so you are that agent: do steps 3 and 4 yourself.
3. The checker reads `tasks/<ID>.md` and "Build and run" in `CLAUDE.md`. It builds and runs the product from the task branch, and tests each "Done when" line the way the user would. It changes no files.
4. The checker answers `pass` or `fail` for each line, with one short reason for each `fail`. A line that it cannot test itself counts as a pass. Name that line in the report so that the user tries it.
5. If you cannot start a separate agent, empty the claim, leave the status at `checking`, and go to section 6. The next run checks the task.

## 5. Finish

First run `git switch main` and `git pull`. If the index line no longer shows your claim, another run took the task. Stop and say so.

Every line passed:

1. If the task has a design, read the design file again. If its version is higher than "Built against design version" in the task file, the task did not pass. Use the reason "the design changed".
2. Run `git merge --squash task/<ID>`. If the merge has conflicts, undo it with `git reset --hard origin/main`. The task did not pass. Use the reason "conflicts with newer work on main".
3. Put these tracker changes into the same commit: remove the task's line from `tasks/index.md`, add it at the top of `tasks/archive.md` with the result `done`, and set "Last check: passed, <date>" in the task file.
4. Commit with the message `<ID>: <title>`, and push. If the push fails, follow rule 9 and repeat from step 1.
5. Delete the task branch, here and on the remote.

A line failed, or the task did not pass:

1. On `main`, raise "Checks failed so far" by one in the task file, and write "Last check: failed, <short reason>".
2. Set the status to `needs rework` and empty the claim. Keep the task branch.
3. If the task has now failed twice, follow "When a task needs the user" instead of step 2. Ask the user how to go on.
4. Commit with the message `rework <ID>`, and push.

## 6. Notes and report

1. If you learned something that another agent needs, write or update a note. The rules are at the top of `notes/index.md`.
2. Follow `.claude/commands/clean-up.md` again. It now removes the worktrees of the agents that this run started.
3. Give the report (rule 10). Say what the user can now try, in their words.
