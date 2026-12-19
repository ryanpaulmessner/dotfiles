---
id: dot-1kz
title: "Guard docket's new review record"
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
close_reason: "Merged in PR 130: MINIMUM git_common includes docket/review; review verdicts were already covered (docket/questions, owner-only window answer). docket/jev is still missing from MINIMUM."
stage: "end"
---

## For you
The guard keeps protecting docket's records when docket adds a new `docket/review` record under Git's common directory, including when docket's own answer is missing or older.
## Why now
docket-u0h adds `docket/review` to docket's guard inventory (`docket guard paths --json`, under `git_common`). docket's `docs/guard-facts.md` says a change to the pinned inventory needs a guard review in claude-hooks. The docket coordinator routed this on 2026-12-19. docket-u0h isn't merged yet; it waits on the owner's design pick. Follows dot-9iw, which added `docket/work-branch` the same way.
## Touches
`agents/claude-hooks/docket-owner.py` MINIMUM `git_common` gains `'docket/review'`. Add a test like dot-9iw's `test_work_branch_is_built_in`: writes under the new record are refused from an answer that omits it, on fallback, and from a linked worktree. Review whether docket-u0h adds any owner command or flag; if it does, add it to MINIMUM the same way.
## Leaves alone
The rest of the guard, and docket.
## How to check
The new test passes and existing guard tests stay green. `task ci:hooks` and `task ci:run` pass.
## Risk or cost
Small; only tightens. Start after docket-u0h merges, so the path name is final. Same file as dot-slp: don't build them at the same time.
## Visual change
No

## Notes
- 2026-12-19 docket: Backlog: Created without an approved epic
- 2026-12-19 user: docket coordinator 2026-12-19: the path stays docket/review. u0h adds one agent command, 'docket review report <id> --note PATH', which is not owner-only, so it stays off MINIMUM owner_commands. It also adds a review question kind; its verdicts (Accept, Send back) are owner-only and come only from the window, not the CLI. No new owner CLI flag. So the change is git_common only. The build should check that the existing window-action and question-record protections already cover review verdicts; it should not add a new rule unless one is missing.
- 2026-12-19 user: 2026-12-19T13:16:47-05:00 docket-u0h merged (docket #411); docket/review is in docket's guard inventory. Released.
