---
id: dot-sj8
title: "Run skills' house-guard test when Claude hook files change"
type: task
status: closed
priority: 2
parent: null
blocked_by: []
related: ["dot-78e"]
supersedes: []
discovered_from: null
labels: []
created: 2026-12-18
closed: 2026-12-19
close_reason: "Merged in PR 115 at the owner-approved head 010b8f8; checks, ci:hooks, ci:run and ci:fmt:check passed. ci:hooks and staged-hook ci:run now run skills pi/house-guard/test.ts against the checkout own agents/claude-hooks; a removed protected name fails 3 checks, and missing node or skills checkout skips with one line. On main after merge task ci:house-guard:test prints all ok. Slow-shfmt flake filed as dot-mvx."
stage: "end"
---

## For you
A change to the Claude hooks in dotfiles can't quietly break pi's guard: the dotfiles hook checks also run the skills test that drives those hooks, so a mismatch shows up before the pull request merges.
## Why now
dot-78e (cf0a59e) narrowed `lint-approval.py`'s protected scripts. skills' `node ~/dev/utils/skills/pi/house-guard/test.ts`, which drives the live `~/.claude/hooks`, then stayed red on skills main until the sk-em2 build noticed. The skills coordinator routed this on 2026-12-18 with its lesson sk-8yn.
## Touches
`taskfiles/ci.yml`, beside `hooks` (`ci:hooks`, unittest discovery in `agents/claude-hooks`) and `claude-hooks:test` in `ci:run`: add a task that runs `node <skills checkout>/pi/house-guard/test.ts`. The skills checkout defaults to `~/dev/utils/skills` and can be overridden by a variable. It runs from both `ci:hooks` and the commit-time `ci:run` when files under `agents/claude-hooks/` (or `agents/claude-hooks.json`) change. It skips with one clear line naming what is missing when node or the checkout is absent, as on GitHub's runners.
## Leaves alone
The skills repo and its test. The guards themselves.
## How to check
After skills sk-em2 merges (it brings test.ts in line with dot-78e): `task ci:hooks` runs the test and passes. Temporarily breaking a protected name in `lint-approval.py` makes it fail. With the checkout path pointed at a missing folder, it prints the skip line and passes.
## Risk or cost
Adds a few seconds to hook-file commits. It depends on another repo's checkout, so a red skills main would block dotfiles hook commits until fixed: that is the point, but it couples the two.
## Visual change
No

## Notes
- 2026-12-18 docket: Backlog: Created without an approved epic
