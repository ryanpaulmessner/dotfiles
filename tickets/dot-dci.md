---
id: dot-dci
title: "Put a time limit on the removal check's shell parser"
type: task
status: closed
priority: 3
parent: null
blocked_by: []
related: ["dot-mvx"]
supersedes: []
discovered_from: null
labels: []
created: 2026-12-19
closed: 2026-12-19
close_reason: "Merged in PR 120 at the owner-approved head e0cbcb4; checks, ci:hooks (211) and ci:run passed. The removal check shell parser now shares one 3 s deadline per hook run and refuses a hang with a named message in about 3.1 s; verdicts unchanged when shfmt answers; measured full-hook worst case 10.05 s. Live via the linked hook. Follow-up dot-zxb for git limits."
stage: "end"
---

## For you
If the shell parser hangs during the removal check, the guard refuses within a few seconds and says why, instead of hanging until the hook's 15-second timeout ends it.
## Why now
The dot-mvx build (2026-12-19) found that the removal walk's `shfmt` call in `agents/claude-hooks/block-dangerous-shell.sh` (`parse()`, around line 306) has no limit of its own. A hang there still fails closed, but only once the 15-second hook timeout runs out: pi reports "could not run" and Claude treats it as a failure. dot-mvx put limits on the other two waits (docket 4 s, shfmt 3 s in `docket-owner.py`).
## Touches
`agents/claude-hooks/block-dangerous-shell.sh` `parse()` and its tests: give the `shfmt` call a limit, keeping the whole run inside the 15-second budget alongside dot-mvx's limits, and refuse with a clear message when it runs out. Test with a stand-in `shfmt` that hangs, and one that's slow but answers.
## Leaves alone
What the removal check allows or refuses once `shfmt` answers. `docket-owner.py` (done in dot-mvx).
## How to check
The hang test refuses with the new message in a few seconds, and the slow test is allowed. `task ci:hooks` and `task ci:run` pass.
## Risk or cost
Small; it only shortens how long a hang takes to refuse.
## Visual change
No

## Notes
- 2026-12-19 docket: Backlog: Created without an approved epic
