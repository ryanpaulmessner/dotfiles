---
id: dot-vtb
title: "Refresh the dotfiles fork and retire legacy coordinator support"
type: chore
status: closed
priority: 1
parent: null
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-17
closed: 2026-12-17
close_reason: "Merged in pull request 2 as 45cc3b1 with all 11 checks passing. The comparison with newer upstream changes moved to dot-4dg by owner decision dot-q-e1219e01db8cad6c."
---

## For you
Keep the work setup current with upstream and use Docket and Herdr for coordination.
## Why now
The fork retains an obsolete launcher and the Mac shell guard fails to recognize quoted messages with the installed parser.
## Touches
Review upstream changes, remove the retired coordinator alias and tracker fallback, and verify shell hooks with the supported tools on macOS. Record what was adopted, adapted or omitted.
## Leaves alone
Work Git identity, local overrides, standalone terminal helpers, other checkouts, running sessions and installed configuration.
## How to check
Compare branch history and the fork delta. Run both CI tasks, Docket checks, shell startup and the matching skills guard suite in isolation. Check literal messages and refusal cases with both parser formats.
## Risk or cost
Shell aliases and shared guards affect future sessions. Review the branch and verify the hook installation separately before switching launchers.
## Visual change
No

## Notes
- 2026-12-17 docket: Backlog: Created without an approved epic
- 2026-12-17 coordinator: Scope decision by the owner (dot-q-e1219e01db8cad6c): the comparison with upstream after 6cba836 moved to dot-4dg. What remains here is publishing e5ad71f.
- 2026-12-17 user: [instruction 68680b9ed5e0] PR #2 (chore/dot-vtb-upstream-retirement): CI check 'Lint: Spelling' failed in run 50105951012 and blocks approval. Docket's Pull requests screen sent it back at 11:51 but showed 'no coordinator to tell': docket coordinator --json reports Herdr unreachable for every repo (likely the docket-lqi.25 timeout), so this note is the hand-off. Read the spelling log once the run finishes, fix it on the branch, push, and confirm checks pass. 'Test: Claude guards' was still pending at 11:51.
- 2026-12-17 user: [instruction 68680b9ed5e0 acting] Read job 154489803803: codespell flags ihs at zshrc:121 and 122. Same check fails on master run 49941164188. Fixing on the branch.
- 2026-12-17 user: [instruction 68680b9ed5e0 paused] Fixed in local commit 618b3d6; CI passes locally. Not pushed: pushes are reserved for the owner. Checks on the pull request still to confirm after the push.
- 2026-12-17 user: [instruction 68680b9ed5e0 seen] lookup found pull request 2 still at e5ad71f and the fix 618b3d6 local only; the rules now allow coordinator pushes
- 2026-12-17 user: [instruction 68680b9ed5e0 acting] Publishing 618b3d6 with closeout.py and all gates.
- 2026-12-17 user: [instruction 68680b9ed5e0 done] All 11 checks passed on b87be99. The owner approved that head and it merged as 45cc3b1.
