---
id: dot-zxb
title: "Put time limits on the guards' git calls"
type: task
status: closed
priority: 3
parent: null
blocked_by: []
related: ["dot-dci"]
supersedes: []
discovered_from: null
labels: []
created: 2026-12-19
closed: 2026-12-19
close_reason: "Merged in PR 121 (2d57e66): docket-owner.py and branch-ticket.py bound each git call with a shared deadline and name git when it times out."
stage: "end"
---

## For you
A hung or very slow `git` can't make the guards wait out the hook's full 15 seconds. They refuse quickly with a message that names git.
## Why now
The dot-dci build (2026-12-19) measured two git calls with no limit, or a repeated limit:
- `agents/claude-hooks/branch-ticket.py` calls `git rev-parse --show-toplevel` with no timeout. With a hung `git`, `git push origin feat-x:feat-x` waited past 25 s; only the hook's 15-second timeout would end it.
- `agents/claude-hooks/docket-owner.py` `checkout_record()` runs `git rev-parse` (3 s each) and isn't cached. One write into a `questions/` path made two calls, 10.05 s in total with docket hanging. A slow-but-answering git and several record-like targets could pass 15 s.

dot-mvx and dot-dci limited the docket and shfmt waits the same way.
## Touches
`branch-ticket.py` and `docket-owner.py` and their tests. Give each git call a limit that fits the shared 15-second budget. Cache `checkout_record()`'s lookups per hook run, or share one git deadline. Refuse with a clear message on timeout.
## Leaves alone
What the guards allow or refuse once git answers.
## How to check
Stand-in `git` tests: hung → refused within the limit; slow but answering → same verdict as today. The measured worst case for a push and a multi-target record write stays well inside 15 s. `task ci:hooks` and `task ci:run` pass.
## Risk or cost
Small; it only shortens how long a hang takes to refuse.
## Visual change
No

## Notes
- 2026-12-19 docket: Backlog: Created without an approved epic
