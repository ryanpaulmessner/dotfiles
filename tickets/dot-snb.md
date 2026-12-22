---
id: dot-snb
title: "Stop the shell guard refusing message text that names destructive Git commands"
type: bug
status: closed
priority: 3
parent: null
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-18
closed: 2026-12-21
close_reason: "Merged in PR 16 (f11d0ba): hard reset, forced clean, forced branch delete and broad checkout or restore are decided in the shell walk; quoted text naming them passes, real commands stay refused with the old patterns as fallback."
---

## For you
Agents can mention a destructive Git command in a message, note or commit message without the shell guard refusing it. Real destructive Git commands are still refused.

## Why now
dot-585 moves the push rule into the shell walker so quoted text no longer trips it. The four other Git rules in the same guard still match raw command text: hard reset, forced clean, forced branch delete and broad checkout or restore. On 2026-12-18 a coordinator's quoted message naming a forced clean was refused.

## Touches
The four grep rules near the top of `agents/claude-hooks/block-dangerous-shell.sh` and their tests. Decide each in the shfmt walker as dot-585 does for pushes, keeping the grep rules as the fallback when shfmt is missing.

## Leaves alone
What each rule refuses, the refusal texts, the push rule, and the other guards.

## How to check
Hook tests, red first:
- Each of the four commands named inside a commit message, a quoted terminal message or a docket note is allowed.
- Each real command is still refused, including through `env`, `sh -c`, `eval`, `xargs`, after `&&`, and with `git -C`.
- With shfmt missing, the grep rules still refuse.

## Risk or cost
Medium. Too loose a check would let a destructive command through when hidden in a string; the walker already handles that for pushes and removals.

## Visual change
No

## Notes
- 2026-12-18 docket: Backlog: Created without an approved epic
- 2026-12-21 user: Owner chose gpt-6.2-sol (Codex) for the build in dot-q-ce9caa1f38f2690c. Launch waits on sk-h8c: launch.py refuses granted pickups.
