---
description: Remove the worktrees, branches and stashes that finished runs left on this computer.
---
# Clean up

This frees disk space on this computer. A worktree is an extra copy of the project, and with its build output it can take 500 MB or more. Runs and their agents leave worktrees behind, so `/next-task` follows these steps at the start and at the end of every run.

Never touch the folder that you work in, the main folder of the project, or the deploy folder `NHOS_deploy`, where `Tools/deploy_itch.py` keeps its build output. Never use `--force` on a worktree, and never delete a folder by hand. When git refuses, leave the thing as it is. A later run tries again.

1. Run `git fetch --prune` and `git worktree prune`. Read the index with `git show origin/dev:tasks/index.md`. The copy in your folder can be old.
2. Look at every other worktree in `git worktree list`. Remove it with `git worktree remove` when all three are true. If a lock is all that stops git, run `git worktree unlock` first.
   - Nothing uses it. One of these is true:
     - You started its agent in this run, and that agent is done.
     - It is the folder of an agent (`agent-*`), or it is on a branch `task/<ID>`, and no file in it changed within the claim timeout in `CLAUDE.md`.
     - It is any other worktree, such as the folder of a Claude app session, and no file in it changed for 1 day.
   - It has no unsaved changes. `git status --porcelain` prints nothing there.
   - Its last commit is on a branch. Git then keeps the work when the folder is gone.
3. A worktree that nothing uses and that has unsaved changes is left from a run that died. If it is on a branch `task/<ID>`, commit the changes with the message `rescue <ID>`, push the branch, and remove the worktree. Otherwise leave it, and name it in your one line.
4. Delete each branch `task/<ID>` whose task is no longer in the index, here and on the remote. Its work is on `dev` already, or the user cancelled the task. Use `git branch -D`, for these branches only.
5. Delete each local branch that `git branch --merged origin/dev` lists and that no worktree uses, with `git branch -d`. Leave `dev`, `main` and every `task/<ID>` branch.
6. Drop each stash that is older than 7 days.
7. Say in one line what you removed. In a run, the line goes into the report.
