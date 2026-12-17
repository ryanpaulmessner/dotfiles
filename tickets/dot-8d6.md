---
id: dot-8d6
title: "Stop hook: a coordinator cannot end its turn with stalled Go tickets"
type: feature
status: closed
priority: 2
parent: null
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-14
closed: 2026-12-14
close_reason: "Merged in pull request 75 (owner approved, dot-q-997563a3a336a427). Hook suite and task ci:run pass on a fresh checkout of master; hook registered with task claude:hooks. Claude Code only per dot-q-cc0e8ec0a06d2bea. Not verified: a real block inside a live Claude Code session."
---

## Why
On 2026-12-14 the docket coordinator ended many turns while six tickets with Go had no build, no hold and no ask. The recorded-asks hook only catches an ask written in chat; it cannot see work that was silently parked.

## What to build
A Claude Code Stop hook for coordinator sessions. It runs docket's stalled list (docket ticket filed the same day in the docket repo) for the repo the session coordinates. If the list is not empty it blocks the stop once and prints each ticket with the three ways out: launch it, record a hold with a reason, or file the question or owner step it waits on.

## Acceptance
- [ ] Only fires in a session labelled as a coordinator, for that coordinator's repo (the global coordinator: its fallback repos too)
- [ ] Blocks at most once per turn, so a real dead end cannot loop
- [ ] Silent when docket is missing or the command fails, with one line on stderr
- [ ] task ci:run passes; the hook has a test with a stalled and a clean fixture

## Ask first
Whether pi coordinators need the same check.

## Notes
- 2026-12-14 user: Owner picked Claude Code only (dot-q-cc0e8ec0a06d2bea): build the Stop hook for Claude coordinators and leave pi alone.
