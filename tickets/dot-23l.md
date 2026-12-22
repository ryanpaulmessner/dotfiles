---
id: dot-23l
title: "Commit guard's --all diff stops rewriting the index"
type: chore
status: closed
priority: 3
parent: null
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-19
closed: 2026-12-19
close_reason: "Merged in PR 144; commit-all guard read no longer writes the index"
stage: "end"
---

## For you
The commit guard no longer writes Git's index when it checks a `git commit --all`, so it can't collide with another Git call in the same checkout over `index.lock`.

## How to check
In a scratch repo with a modified tracked file, run the guard on `git commit -a -m x` under `GIT_TRACE2_EVENT` and confirm no index write events (5/5 trials); `task ci:hooks` passes.

## Visual change
No

## Notes
Found by skills sk-fbr (not the cause of the 12-19 index-lock failures, which were parallel Git calls in a build). `agents/claude-hooks/block-sensitive-commit.sh` line 81 runs `git -C "$repo" diff HEAD --no-ext-diff` for `--all`. On git 2.56.1, Trace2 showed it writes the index 5/5 times even with `GIT_OPTIONAL_LOCKS=0`; adding `-c diff.autoRefreshIndex=false` stopped all 5. Change it to `GIT_OPTIONAL_LOCKS=0 git -C "$repo" -c diff.autoRefreshIndex=false diff HEAD --no-ext-diff`. The plain-commit path (`diff --cached`) showed no index writes in 20 trials; leave it. Standalone: one-line fix, no epic fits.
- 2026-12-19 docket: Backlog: Created without an approved epic
