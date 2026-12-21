---
id: dot-22c
title: "Enforce merge and push rules for ticket folders linked to a separate code repo"
type: feature
status: closed
priority: 2
parent: null
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-17
closed: 2026-12-18
close_reason: "Merged in PR #13: the shell guard refuses direct pushes and non-work-branch merges in linked code repos, and limits closeout.py publish from linked ticket folders to the repo coordinator. The merge approval switch is unchanged."
---

## For you
When a ticket folder is linked to a separate code repo, agents can merge only into the branch you permitted and can push only through the coordinator's publish command.

## Why now
Docket is gaining ticket folders that link to a code repo stored elsewhere. The shell guard assumes that tickets and code share one repo, so it cannot tell which targets the link permits.

## Touches
The shell guard in `agents/claude-hooks`, its tests and the guard sections of AGENTS.md. For a linked repo:
- Refuse a merge into any target the link does not permit.
- Allow a feature branch push only from the repo coordinator's publish command.
- Refuse pushes to the work branch and the default branch, and every force push.
- Read the names of private repos from a local file outside this repo, never from tracked code or fixtures.

## Leaves alone
Repos without a link behave as they do now. Do not switch on the merge approval check for linked repos and do not relax the older guard. Both are separate owner steps after this ticket's tests pass.

## How to check
Hook tests, red first, with disposable repos and made-up names:
- A merge into a target that is not permitted is refused, and one into the permitted target still needs the recorded approval for the current head.
- Feature branch push: allowed from the coordinator's publish command, refused from a build, an owner chat and a direct command.
- Pushes to the work branch or default branch are refused, as is each form of force push.
- A missing or unreadable link or local names file refuses instead of allowing.
- Repos without a link give the same results as before.
- The merge approval check is tested against a linked repo before the older guard is relaxed.

Run task ci:hooks and task ci:run. Search the diff for private repo names before publishing.

## Risk or cost
Medium. Too loose a rule could let an agent merge or push to a protected branch. Too strict a rule blocks normal work in linked repos. This cannot start until Docket enforces the permitted target and the skills publish command supports linked repos.

## Visual change
No

## Notes
- 2026-12-17 docket: Backlog: Created without an approved epic
- 2026-12-17 coordinator: Blocked by docket-v2x (Docket enforces the permitted merge target) and sk-rsl (the skills publish command supports linked repos). Both are in other repos, so check them by hand before starting.
