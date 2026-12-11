# Running /next-task in a desktop-app worktree

The Claude desktop app starts a session in its own worktree, cut from `main`, and git won't check out `dev` there, because the main folder has it. Where a step says "switch to dev", stay on the worktree's own branch and run `git fetch` and `git reset --hard origin/dev` (only while that branch holds nothing unpushed). Push tracker commits with `git push origin HEAD:dev`. A task branch works as usual: `git switch -c task/<ID>`, then switch back to the worktree's branch for each tracker step. Before you delete `task/<ID>`, remove the checker's worktree, which still has that branch checked out.

An editor task (rule 13) is built in the main folder all the same: work there with `git -C <main folder>` and Bash, on `task/<ID>`, and leave the folder on that branch for the checker. Do the tracker steps and the squash in the worktree. After the push, in the main folder run `git fetch`, `git branch -f dev origin/dev` and `git switch dev`: then only tracker files change on disk, and no asset moves under the open editor (T118).

- Delete if: `/next-task` gives its own steps for a worktree.
- Last confirmed useful: 2026-12-10
