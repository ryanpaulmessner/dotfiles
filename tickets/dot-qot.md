---
id: dot-qot
title: "Merge guard refuses squash and rebase merges"
type: task
status: closed
priority: 2
parent: null
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-19
closed: 2026-12-19
close_reason: "Merged in PR 138: merge guard refuses gh pr merge --squash/--rebase/-s/-r before any approval lookup."
stage: "end"
---

## For you
Agents can no longer squash or rebase a pull request: the merge guard refuses gh pr merge with --squash, --rebase, -s or -r, so every merge keeps its commits and its approved head. Once this merges, the docket coordinator files a step for you to turn off squash and rebase in GitHub's settings.

## Why now
Docket's owner-approved merge-strategy spec (docket docs/specs/merge-strategy.md, decision 22; breakdown approved in docket-q-d8480292c2152481). Requested by the docket coordinator. Can land before the approval_carried ticket.

## Touches
The gh pr merge check (agents/claude-hooks/merge-approval.py or the shell guard's merge walk, whichever parses merge flags) and its tests. Check whether skills' pi house-guard and agy hook check merges; route any skills change to the skills coordinator.

## Leaves alone
Head pinning, --auto refusal, shell-string checks, accepted reasons, every other guard.

## How to check
Hook tests: gh pr merge with --squash, --rebase, -s, -r (and combined short flags such as -sd) is refused before any approval lookup; --merge and -m with a matching pin behave as before. This guard is a protected path, so its own pull request needs your Approve.

## Risk or cost
Medium: a merge guard. A flag-parsing gap would let a squash through; a too-broad match would refuse plain merges.

## Visual change
No

## Notes
Same file as dot-hfs (typed verdicts) and the approval_carried ticket; build in sequence or let publish merge.
- 2026-12-19 docket: Backlog: Created without an approved epic
- 2026-12-19 user: 2026-12-19T15:45:28-05:00 skills: test.ts example change filed as sk-vaj (needs Go). house-guard and the agy hook only run dotfiles' merge-approval.py, so dot-qot covers them once installed. dot-qot's ci:hooks gate goes red on the house-guard test until sk-vaj merges.
