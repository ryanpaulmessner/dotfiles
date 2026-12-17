---
id: dot-v1l
title: "Merge guard's refusal advises filing a merge question"
type: bug
status: closed
priority: 3
parent: null
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-13
closed: 2026-12-13
close_reason: "Merged in pull requests 66 and 68 (owner approved, dot-q-a65738d8fd14f7ca and dot-q-05f07196d58a6a0f; wording accepted in dot-q-b655bfdfc536d16e). Hook suite passes in the main checkout."
---

When block-dangerous-shell.sh (merge-approval.py) refuses an unclear pull-request merge command, for example one chained with other commands, its advice line tells the agent to file a docket confirm question titled 'Merge PR?'. The owner's rule is the opposite: never a question for a pull request; approval comes only from the Pull requests screen. Reported by the skills coordinator and seen here.

## Acceptance

- The refusal says to run the merge as a single plain command in its repo, and that approval comes from the owner's Approve on the Pull requests screen.
- It no longer prints a docket question command.
- A test pins the advice text.
