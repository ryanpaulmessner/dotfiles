---
id: dot-td7
title: "Let the merge guard accept docket's approved_at field"
type: task
status: closed
priority: 1
parent: null
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-16
closed: 2026-12-16
close_reason: "Merged in PR 102 (fcb53d1). Merge guard accepts optional approved_at (null or RFC 3339); live hook tests pass. Docket notified to merge docket-qd0."
---

## For you
Docket will start reporting when you approved a pull request. Our merge guard currently refuses any approval record with a field it doesn't know, so once docket ships that field every merge would be refused. This teaches the guard the new field so merges keep working.

## Why now
Docket ticket docket-qd0 adds an optional sixth key, `approved_at` (an RFC 3339 time or null), to `docket pull show URL --json`. The skills merge queue (sk-3bm) needs it. `agents/claude-hooks/merge-approval.py` requires exactly five keys (`version`, `pull`, `head`, `approved`, `reason`), so docket's change cannot merge until this one is live. Requested by the docket coordinator on 2026-12-17.

## Touches
`agents/claude-hooks/merge-approval.py` and its tests: accept the five keys with or without `approved_at`. When present it must be null or a string that parses as an RFC 3339 time with an offset; anything else is refused like any malformed record. Unknown keys are still refused. The approval decision itself (approved, owner_approved, head equals the pin) is unchanged and does not use `approved_at`.

## Leaves alone
The checkout query (`docket pull checkout`), the pin rule, role checks and every other guard.

## How to check
Guard tests with stand-in docket records: five keys -> as today; plus `approved_at` null or a valid time -> as today; `approved_at` as a number, empty string, non-RFC 3339 text or a time without an offset -> refused as malformed; any other extra key -> refused. Live: after merge, a real approved pull request merges through the guard with today's docket and again once docket-qd0 is installed.

## Risk or cost
Low. It widens the accepted record by one optional, validated field. A mistake could refuse every merge until reverted, which the live check after merge catches.

## Visual change
No

## Notes
- 2026-12-16 docket: Backlog: Deferred by request
