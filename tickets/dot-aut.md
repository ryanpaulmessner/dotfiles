---
id: dot-aut
title: "Stop hook keeps blocking the global coordinator about work it may not act on"
type: bug
status: closed
priority: 2
parent: null
blocked_by: []
related: ["dot-zjd"]
supersedes: []
discovered_from: null
labels: []
created: 2026-12-15
closed: 2026-12-15
close_reason: "Merged in pull request 89 (owner approved at head d8ee4e6). Main checkout synced; the live hook has the once-per-list memory; hook suite (124 tests) and task ci:run pass on a fresh checkout of master. Not verified: the live global coordinator's next stops (asked it to confirm)."
---

## For you
The global coordinator can end its turns again. Today it is stopped at the end of every turn by the same reminder about three approved form-engine tickets, even after it has told you about them once.
## Why now
Reported by the global coordinator on 2026-12-15: the reminder fired three turns in a row, including turns that had nothing to do with form-engine. It costs a turn each time and buries real reminders.
## Touches
agents/claude-hooks/stalled-go.py and its tests. For repos that have no coordinator and are routed to the global one, the hook should remind once per set of tickets and then stay quiet until that set changes.
## Leaves alone
Reminders for a repo's own coordinator (they keep blocking until the ticket is launched, held or asked about). The rule that the global coordinator does not launch, hold or file for those repos. Docket itself.
## How to check
Hook tests: with the same stalled tickets in a routed repo, the first stop is blocked with the notice and the following stops pass; when a ticket is added to the set, the next stop is blocked once more. A repo coordinator's stop is still blocked every turn.
## Risk or cost
The hook must remember what it already reported, in a small state file outside the repo. If that memory is wrong, a reminder could be missed for a repo with no coordinator; the owner still sees those tickets in the docket window.
## Visual change
No

## Evidence
stalled-go.py prepends 'Notify the owner once; leave these actions to the repo coordinator.' for the global session but keeps no record that the notice was given, so the block repeats (it only skips stop_hook_active continuations). Seen with fe-irb.2, fe-irb.3 and fe-lwp.19 in form-engine, which docket coordinator --json lists as covered by the global coordinator.

## Notes
- 2026-12-15 docket: Backlog: Created without an approved epic
