---
id: dot-98a
title: "Scoped coordinators cannot merge, and do not lock out the repo coordinator"
type: feature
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
close_reason: "Merged as pull request 100 (01a64c2) at the owner-approved head; base had not moved since the publish gate (186 guard tests, task ci:run). Live: this coordinator resolves as an unscoped coordinator and still runs coordinator-only commands; earlier owner-request refusals unchanged. Not verified: a real scoped coordinator (none can start yet), a real merge through the new path (next approved pull request), macOS."
---

## For you
When you start a coordinator for one initiative, it cannot merge pull requests; only the repo coordinator merges, as you decided. And starting it does not lock the repo coordinator out: the guards see the two as different sessions, not as a duplicate.

## Why now
You approved the spec for one coordinator per initiative (docket `docs/specs/epic-coordinators.md`, decision 17; published in docket-q-8f88f211a6391791). Docket ticket docket-8i6 is the spec; the skills merge-queue ticket depends on this one.

There is a second reason this must land before the first initiative coordinator starts. Since dot-wpb, the guards treat a second live `role=coordinator` session in the same main checkout as a conflict, and a conflicting session is refused the coordinator-only commands. An initiative coordinator carries `role=coordinator` plus `scope=<epic id>` in the same checkout, so today starting one would make the repo coordinator a "conflict" and refuse it launches, holds, pushes and merges.

## Touches
In `agents/claude-hooks`:

1. `coordinator.py` identity: scope is part of identity (spec decision 9 and its builder check). Two coordinators in one checkout conflict only when they have the same scope; no `scope` label means the repo coordinator. A malformed or empty scope label never counts as the repo coordinator: treat it as unknown.
2. The merge guard (`merge-approval.py`, reached from the shell guard) refuses `gh pr merge` from any session whose live Herdr labels carry `scope`, with a message telling it to hand the approved pull request to the repo coordinator. A session with `HC_TERMINAL_ID` set whose labels cannot be read is refused too. The repo coordinator, the global coordinator and sessions outside Herdr merge exactly as today.
3. Tests for both, and the merge and role paragraphs of `AGENTS.md`.

## Leaves alone
Which session gets which notices, the merge queue and launching (docket and skills). The turn-end checks' per-scope queues (separate ticket). Every other guard rule (decision 17: only merge changes). The global coordinator's merge rule in repos with a repo coordinator: the spec enforces that in the global instructions, not by this label.

## How to check
Guard tests with a stand-in Herdr: a scoped coordinator's `gh pr merge` is refused in every form the merge guard already recognises; the repo coordinator's is allowed with a recorded approval as today; a repo coordinator and a scoped coordinator live in the same checkout are both identified as coordinators, not conflict; two coordinators with the same scope conflict; a malformed scope is unknown. After merge: the dotfiles coordinator still merges the next approved pull request.

## Risk or cost
Medium. A mistake in identity could lock the repo coordinator out of merging or let a scoped session merge. Each merge already makes one Herdr read for labels when the shell guard needs them; this adds no new process to ordinary commands.

## Visual change
No

## Notes
- 2026-12-16 docket: Backlog: Deferred by request
