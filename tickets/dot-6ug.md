---
id: dot-6ug
title: "Make the Stop hook question tests pass when the Mac is busy"
type: bug
status: closed
priority: 1
parent: null
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-17
closed: 2026-12-18
close_reason: "Merged in PR #10: the Stop hook looks up cited questions in parallel within its 2 second total, so a busy checkout still counts."
---

## For you
Commits in dotfiles stop failing at random when the Mac is busy. Today a load average above 20 made the commit check fail in about one run in three.

## Why now
Found on 2026-12-17 while committing dot-bjw. dot-77u (pull request 9) gave each cited-question lookup in `recorded-asks.py` only 350 ms. The tests' stub `docket` is a Python script, which took over 350 ms to start under load. On master, `test_recorded_asks` failed once in three runs at load 22. The coordinator's review measured the real `docket` at 44 ms and missed that the stubs are slower.

## Touches
`agents/claude-hooks/recorded-asks.py` and its tests. Give each lookup the 1 second the old question listing had, inside the same 2 second total, or let the tests wait longer without changing the hook's limit.

## Leaves alone
What the Stop hook reminds about and when, and the other guard tests.

## How to check
Run `test_recorded_asks` 10 times while the Mac is busy. None fail. A slow listed checkout still cannot hold the hook past its total budget.

## Risk or cost
Low. A longer limit only delays a Stop hook that is already about to remind.

## Visual change
No

## Notes
- 2026-12-17 docket: Backlog: Created without an approved epic
