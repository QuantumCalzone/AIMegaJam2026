---
from: quantumcalzone
updated: 20261119T2246Z
---

# Dispatcher ledger (Mac)

- Working on: dispatching `Docs/Plan.md` tasks from this Mac, as `Docs/LaunchAgents.md` says. I do no task work.
- Editor: not using (I only start sessions)
- Other machine: none working. `ListAgents` shows no task session (20261119T2235Z), and no lock of ours is held. The two-machine split is not in use.
- `dev` = `origin/dev` at `d72754e` (T92 prep), at 20261119T2244Z. The folder was clean then.
- Session starts: a start works on a message George types here, and on the first wake that follows such a turn. On later wakes the app refuses it: put up a card (`own_initiative`) for him to click, and start it with only its `proposal_id` on his word, or start anew on his next typed message and withdraw the card.
- George's word at 20261119T0130Z, 0310Z, 0419Z, 0651Z, 0721Z and 2235Z: start as many pending tasks as can run in parallel, hold back any that conflict until the others finish.
- **I hand out the editor.** A session that waits ends with `BLOCKED: waiting for the editor` and takes the editor only on a message from the dispatcher. No session uses the editor now.

## Open tasks

| Task | State | Machine | Holds while it runs | Notes |
|---|---|---|---|---|
| T91 main as production | not started. Left for the PC, on George's word (20261118). It is the only task that blocks anything now | PC | `Tools/deploy_itch.py`, `Content/Python/nhos_itch_deploy.py`, `CLAUDE.md`, `README.md`, `Agents/README.md`, `Docs/LaunchAgents.md`, `Docs/TwoMachines.md`, `Docs/Builds.md`; outside the repo: `main` and its protection | never start it here, unless George says so. It needs his answers: how a release merges, his OK on `main`'s protection, his word for the first release |
| T92 Mac upload | not ready (T91). Its prep is pushed: `Docs/tasks/T92-build.md` (`d72754e`). It found: no butler on this Mac (a 9.6 MiB download, on George's OK), no butler sign-in, and 20 GiB of free disk where a package and its tests want 30 GiB or more | Mac | editor closed for packaging (ask George first); `Tools/deploy_itch.py`, `Content/Python/nhos_itch_deploy.py`, `Docs/Builds.md`, `CLAUDE.md`, `README.md`, `Docs/ItchPage.md` | start when T91 is checked: "Start from `Docs/tasks/T92-build.md`". It needs his `butler login`, free disk, and his OK before the `mac` file is shown |

Done, all checked and pushed, claims released, status files gone: T102, T103, T104, T109, T106, T110, T85, T34 (`ac69598`), T61 (`72c00ed`). Every other task in the plan's Open list is done.

## Lanes

- Editor lane: empty. No open task for this Mac needs the editor until T92.
- No-editor lane: empty.
- Nothing is left to start here until T91 is checked on the PC, or George says that T91 runs here.

## Locks seen (20261119T2235Z)

- Ours: none. No claim, no asset lock.
- All other locks: Robotresistance's own assets. Not ours; left alone.
- The local lock cache `.git/lfs/lockcache.db` was corrupt twice on 20261118. Every brief says how to recover.

## Sessions started

| Name | Session id | Started (UTC) | Work | Now |
|---|---|---|---|---|
| `t92-prep-build-sheet` | `local_efbcf7c7-6944-4a06-970d-1971b36cfb40` | 20261119T2239Z | T92 prep | done and pushed; idle, not archived |

Ended and archived: every earlier session, the last being `t110-prop-swap`, `t34-in-show-screen` and `t61-stagehand-rest` (`local_b5d39f44-…`).

## Open asks to George

- T91 on the PC: it gates T92 and the first release. Told him at 2240Z and 2246Z.
- For T92 later: free disk space on this Mac (20 GiB free now), his OK to download butler, his `butler login`. Told him at 2246Z.
