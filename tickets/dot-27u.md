---
id: dot-27u
title: "Let the merge guard accept docket's records-only verdict"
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
close_reason: "Merged in PR 123: the merge guard accepts docket's records_only verdict (no owner time, pinned head); AGENTS files name the opt-in exception."
stage: "end"
---

## For you
**This is the first change that lets a pull request merge without your Approve.** Only a pull request that changes nothing but `tickets/`, into the work branch of a project where you've turned on `records_merge = true`. Docket decides that and the merge guard accepts it. Everything else still needs your Approve for its current head.
## Why now
docket-0my has your Go: "the coordinator may merge a tickets-only pull request into the work branch without Approve", opt-in per project. Docket now answers `docket pull show` with `reason: records_only` (`approved: true`, `approved_at: null`). It does that only when:
- every changed path, both sides of renames included, is under `tickets/`
- the target is the work branch
- the full file list was read
- required checks pass

Nothing loosens until the guards accept that reason. The docket coordinator routed this on 2026-12-19. Proposal, with the exact diff and tests: `~/dev/utils/docket/builds/docket-0my/report.md`, under "Guard proposals". Its own checks: 32 tests pass with the patch and the new one fails without it, and docket's `verify-merge` passes against the patched hooks.
## Touches
- `agents/claude-hooks/merge-approval.py`: accept `reason: records_only` only with `approved_at` null or absent. A records-only verdict that carries an owner time is refused as unexpected.
- The head pin and the `--auto` refusal stay unchanged.
- `test_records_only_verdict` in `agents/claude-hooks/test_merge_approval.py`, as proposed.
- The README line in `agents/README.md`.
- Also needed: the shared `~/dev/AGENTS.md` (`agents/dev-root/AGENTS.md`) and this repo's AGENTS.md say "Merge only after I select Approve". Both need the records-only exception added, so agents' instructions match the guard.
## Leaves alone
- skills `pi/house-guard/test.ts`: its records case is skills' to file. It runs in dotfiles' `ci:hooks` (dot-sj8), so coordinate the order: dotfiles first, or both together.
- Docket itself.
- Turning `records_merge` on for any repo: that's the owner's per-project choice.
- Dotfiles' own records pull requests also change `builds/`, so they wouldn't qualify as tickets-only today.
## How to check
- `test_records_only_verdict` fails before the change and passes after.
- All existing merge-approval tests pass.
- `task ci:hooks` passes, including the house-guard test, with or without skills' matching change.
- With `records_merge` off, `docket pull show` never returns `records_only`, so nothing changes until a project opts in.
## Risk or cost
This guard is what enforces your approval of merges. The new path trusts docket's `records_only` verdict, including its check that only `tickets/` changed, the same way it trusts `owner_approved` today. A docket bug there would let a non-tickets change through without you. That's mitigated by the head pin, required checks and the per-project opt-in.
## Visual change
No

## Notes
- 2026-12-19 docket: Backlog: Created without an approved epic
- 2026-12-19 user: 2026-12-19: the skills half is sk-98x (house-guard test.ts records case). It lands after this one, per the skills coordinator.
