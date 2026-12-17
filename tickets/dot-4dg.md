---
id: dot-4dg
title: "Compare and merge the upstream dotfiles changes after 6cba836"
type: chore
status: closed
priority: 2
parent: null
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-17
closed: 2026-12-17
close_reason: "Merged in pull request 5 with all 11 checks passing. Includes every upstream commit through 84ac2d8."
---

## For you
Bring in the upstream dotfiles changes made after the last merge, without losing the Mac and work settings in this fork.

## Why now
dot-vtb covered the local compatibility work only. Upstream advertised a newer version, ee179b1, whose contents could not be read from this Mac. You chose on 2026-12-17 (question dot-q-e1219e01db8cad6c) to track that comparison separately.

## Touches
Compare upstream after 6cba836 with this fork. Record each change as adopted, adapted or left out, then merge the accepted changes on a branch.

## Leaves alone
Work Git identity, machine-specific override files, running sessions and installed hooks.

## How to check
The upstream version is readable from this checkout and every commit after 6cba836 is accounted for in the review. Run task ci:hooks, task ci:run, python3 -B scripts/test-dotfile-symlink.py and docket check. A new zsh starts cleanly.

## Risk or cost
Upstream changes can overlap the Mac hook and shell edits. It cannot start until the upstream repository, currently "not found" from this Mac, or a copy of it is readable here.

## Visual change
No

## Notes
- 2026-12-17 docket: Backlog: Created without an approved epic
