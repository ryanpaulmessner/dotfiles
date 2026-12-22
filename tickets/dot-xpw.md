---
id: dot-xpw
title: "Guard owner records in their new docket location"
type: task
status: closed
priority: 1
parent: null
blocked_by: []
related: ["dot-vu4"]
supersedes: []
discovered_from: null
labels: []
created: 2026-12-18
closed: 2026-12-18
close_reason: "Merged in PR 113 at the owner-approved head 5ffb738; checks, ci:hooks (200) and ci:run passed. The live guard (~/.claude/hooks/docket-owner.py links to the repo file) now accepts both guard paths schemas and protects <data_root>/records; verified against the sh3.7 debug binary with no fallback, record writes refused and docket ready allowed. docket-sh3.7 can install once skills sk-em2 is in."
stage: "end"
---

## For you
Docket can move your owner records (Go marks, holds, approvals, questions, steps) to their new home without the Claude and pi guards losing track of them or refusing every docket command.
## Why now
docket-sh3.7 (branch feat/docket-sh3.7-owner-records, docket worktree docket-ownerrecords) moves owner records to `<XDG_DATA_HOME>/docket/records/<repo>-<hash>/`. Its `docket guard paths --json` renames `git_common` to `legacy_git_common` and adds `owner_records` (a folder) and `owner_record_names`. Docket is holding sh3.7 until this and skills sk-em2 are merged and installed. Routed by the skills coordinator from docket on 2026-12-18.

Confirmed in `agents/claude-hooks/docket-owner.py`: `read_inventory` raises QueryFailure unless the keys are exactly the old set, so the new docket's answer always fails. The guard then uses MINIMUM, which has no records folder, and refuses all docket commands. Installed today, the new docket would leave owner records unguarded and stop every Claude and pi session from running docket.
## Touches
`agents/claude-hooks/docket-owner.py` and its tests under `agents/claude-hooks/`:
- Accept both schemas: the old keys, or the new keys (`legacy_git_common`, `owner_records`, `owner_record_names`). Reject anything else, as now.
- Protect writes anywhere under `owner_records` (each repo's folder inside it), and keep protecting the legacy `.git/docket/...` names from either schema.
- Check `owner_records` is the expected path under `data_root`, as `config` and `data_root` are checked today.
- Add `records` to MINIMUM's `data` list, so the fallback protects the new folder too.
- Tests for both schemas, a write into a repo's records folder refused, a legacy `.git/docket/go` write still refused, and fallback covering `records`.
## Leaves alone
docket itself (sh3.7) and skills house-guard (sk-em2). The other guard rules and the hook registration.
## How to check
`task ci:hooks` and `task ci:run` pass. With the sh3.7 build's docket binary on PATH, `docket guard paths --json` parses without fallback, and a write into the records folder is refused.
## Risk or cost
Medium: this guard protects owner approvals. The new code must not widen access for either schema. It must merge and be installed before docket installs sh3.7.
## Visual change
No

## Notes
- 2026-12-18 docket: Backlog: Created without an approved epic
