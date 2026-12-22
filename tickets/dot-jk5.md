---
id: dot-jk5
title: "Gate docket's newer owner commands in the guard's built-in list"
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
close_reason: "Merged in PR 137: test pins that the 12 newer owner commands are refused on fallback. The guard was already correct: every docket command at command head is refused when guard paths fails."
stage: "end"
---

## For you
When docket can't answer the guard's question about its records, the guard falls back to a built-in list. That list is missing 12 commands only you should run, including answering a question, marking a step done and setting Go. An agent could run them while docket's answer is unavailable.

## Why now
dot-j59 compared the live answer with the built-in list and found the gap: check, go, park, pull unpair, question answer, question reopen, remote act, repo add, step cannot-do, step done, triage, unpark.

## Touches
MINIMUM owner_commands in agents/claude-hooks/docket-owner.py and its tests.

## Leaves alone
The rest of the guard, the docket repo, live settings.

## How to check
Each of the 12 is refused on fallback in a test, red first. 'docket check' as coordinators run it still passes. ci:hooks and ci:run pass.

## Risk or cost
'check' may be owner-only in some forms only; adding it blindly would block coordinators' 'docket check' on fallback. Match docket's own owner/non-owner split.

## Visual change
No

## Notes
Found in builds/dot-j59/report.md (seam 2).
- 2026-12-19 docket: Backlog: Created without an approved epic
- 2026-12-19 user: 2026-12-19T14:35:39-05:00 Build found the premise false: on fallback every docket command at command head is already refused (QueryFailure, exit 5), and MINIMUM owner_commands only feeds read_pipe. Coordinator chose A: test-only pinning that the 12 are refused on fallback; MINIMUM unchanged.
