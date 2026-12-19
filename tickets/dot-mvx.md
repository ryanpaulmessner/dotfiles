---
id: dot-mvx
title: "Stop the guards refusing commands when the shell parser starts slowly"
type: bug
status: closed
priority: 2
parent: null
blocked_by: []
related: ["dot-sj8"]
supersedes: []
discovered_from: null
labels: []
created: 2026-12-19
closed: 2026-12-19
close_reason: "Merged in PR 117 at the owner-approved head 3a44a31; checks, ci:hooks (206) and ci:run passed. Reproduced the false refusal from the 2 s docket guard paths limit; guard paths now waits 4 s and every shfmt parse in a run shares one 3 s deadline, still failing closed (both hanging refuses in 7.04 s). house-guard test passed 10/10 under ci:hooks load. Live via the linked hook file. Follow-up dot-dci for the removal walk parser."
stage: "end"
---

## For you
Under heavy load (a parallel commit check or several builds at once), the Claude and pi guards stop refusing legitimate commands at random because their shell parser was slow to start.
## Why now
The dot-sj8 build saw `node pi/house-guard/test.ts` fail once in 3 commit-time runs on 2026-12-19: `FAIL allow docket dep rm docket-dnc.11 docket-dnc.17` (exit 201). It passed on every other run. Suspected cause, from the code and not yet reproduced: `shell_tree()` in `agents/claude-hooks/docket-owner.py` gives `shfmt -ln <dialect> --to-json` 1 second (`timeout=1`). A timeout is a SubprocessError, which becomes QueryFailure, so the guard refuses (fails closed). `shfmt` starts through a mise shim, and that can take longer than a second under load. Since dot-sj8, commits that touch hook files run this test, so the flake would block them intermittently.
## Touches
`agents/claude-hooks/docket-owner.py` `shell_tree` and its tests. First reproduce the failure: run the guard on `docket dep rm a b` under CPU load, or with a stand-in `shfmt` that sleeps longer than the limit. Then fix the cause. Likely fixes: a limit that fits inside the hook's 15-second budget (for example 5 seconds, keeping both dialects within it), or resolving the shim once. The guard must still fail closed when shfmt is missing or hangs.
## Leaves alone
What the guard allows or refuses once shfmt answers. The skills repo.
## How to check
A test with a slow stand-in shfmt (under the new limit) is allowed, and one that hangs is still refused. The house-guard test passes 10 times in a row under `ci:run`. `task ci:hooks` and `task ci:run` pass.
## Risk or cost
Small. A longer limit delays the refusal when shfmt hangs, but never allows anything new.
## Visual change
No

## Notes
- 2026-12-19 docket: Backlog: Created without an approved epic
- 2026-12-19 user: Scope widened by coordinator on 2026-12-19 after the build's reproduction: the observed refusal comes from read_inventory's 2-second limit on 'docket guard paths --json' (a slow docket start gives the same 'Check docket guard paths' refusal), not shfmt, which only runs after that query fails. Option A: raise both limits within one budget well inside the hook's 15 seconds, still failing closed, with slow, hang and missing tests at both seams.
