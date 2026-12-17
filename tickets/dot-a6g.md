---
id: dot-a6g
title: "Make the check run leave no stray files and cover every guard test"
type: chore
status: closed
priority: 2
parent: null
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-16
closed: 2026-12-16
close_reason: "Merged as pull request 96 (a44f7ab) at the owner-approved head. The new GitHub job Test: Claude guards passed on the real runner (166 tests, 1 expected skip). task ci:run in the main checkout leaves no bytecode."
---

## For you
Publishing a change no longer fails because the check run left stray files behind, and the checks GitHub runs cover every guard test, so the coordinator can stop repeating the full suite by hand after each merge.

## Why now
You chose "Mechanical fixes" and "Fewer repeat gate runs" in docket question docket-q-b7a29bbe65677737 on 2026-12-16. `task ci:run` starts several hook tests without the no-bytecode flag, which leaves a `__pycache__` folder in the worktree; publish then refuses the dirty tree (twice this week). It also runs only some of the hook test files: `test_roles.py` and `test_stalled_go.py` are not in it.

## Touches
`taskfiles/ci.yml`: the hook test tasks run without writing bytecode, and every `test_*.py` under `agents/claude-hooks` runs (one discover task instead of a list that goes out of date). Tests that need tools CI lacks skip with a message. The Checks section of `AGENTS.md`.

## Leaves alone
The hooks themselves. The commit-msg hook still runs `task ci:run`. The backup tests.

## How to check
In a clean worktree run `task ci:run`, then `git status --short` prints nothing. Add a failing assertion to `test_roles.py`: `task ci:run` fails. The pull request's GitHub checks show the hook tests ran or skipped by name.

## Risk or cost
Low. `task ci:run` also runs on every commit; the full hook suite takes about a minute, so commits get slower. If that is too slow, the commit hook keeps the short list and only CI runs the full discover; the build measures and reports before choosing.

## Visual change
No

## Notes
- 2026-12-16 docket: Backlog: Deferred by request
