---
id: dot-zhq
title: "task doctor prints only its results"
type: bug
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
close_reason: "Merged in PR 132: the doctor task is silent, so task doctor prints only its results."
stage: "end"
---

## For you
`task doctor` prints only its results. Today it first prints its whole 170-line shell script, so you have to scroll past the code to find the checks.
## Why now
Seen on 2026-12-19 when the owner ran `task doctor` after `task codex:hooks` (dot-jip): Task echoes the command before running it because the `doctor` task isn't silent.
## Touches
`Taskfile.dist.yml` `doctor`: add `silent: true`, or the Task equivalent the repo already uses elsewhere.
## Leaves alone
What doctor checks, and its exit status.
## How to check
`task doctor` output starts with `🔍 Dotfiles Health Check` and contains no script text. Its exit status is unchanged when a check fails. `task ci:run` passes.
## Risk or cost
Tiny.
## Visual change
No

## Notes
- 2026-12-19 docket: Backlog: Created without an approved epic
