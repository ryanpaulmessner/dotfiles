---
id: dot-inp
title: "Guards: work on the Python the Mac has, not only Python 3.14"
type: bug
status: closed
priority: 1
parent: null
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-14
closed: 2026-12-14
close_reason: "Merged in pull request 86 (owner approved at head efe89b4, dot-q-f7f5312e2f549fd4). Hook suite, registrar tests and task ci:run pass on a fresh checkout of master; hooks re-registered with task claude:hooks (old python3 -I strings gone, repeat run reports current); the main checkout's guards run through the launcher. Not verified: macOS and a real old Python (stand-in only); the owner runs the Try it steps on the Mac."
---

## Why
The owner-record check uses os.path.ALLOW_MISSING, which exists only in Python 3.14 (two places in agents/claude-hooks/docket-owner.py). On a machine whose python3 is older, the file-write guard raises an error and, because guards fail closed, every Edit and Write is refused. The work Mac is adopting these dotfiles now (docket-e7x) and macOS commonly ships an older python3. Found by the skills coordinator (sk-gu6); the pi checker has a resolver that works on Python 3.9 to port from: pi/house-guard/check-file.py in the skills repo, branch feat/sk-gu6-approvals-guard.

## Acceptance
- [ ] Decide and state the oldest Python the hooks support, from what the Mac actually has (ask the owner for the output of python3 --version there if unknown)
- [ ] Every hook script under agents/claude-hooks and scripts/claude-hooks.py runs on that version: no ALLOW_MISSING, and any other newer-only feature (for example tomllib needs 3.11) replaced or guarded
- [ ] Behaviour on Python 3.14 is unchanged: the existing hook suite passes, and the suite also passes under the oldest supported version (or a CI job proves it)
- [ ] task ci:run passes

## Ask first
Whether to make the hooks run on the Mac's stock python3, or to require a newer python3 on the Mac through the dotfiles install (the hooks call python3 by name).

## Notes
- 2026-12-14 docket: Backlog: Created without an approved epic
- 2026-12-14 user: Correction: os.path.ALLOW_MISSING appears once outside tests (docket-owner.py, in file_write), not twice. About 17 other lines in the hook scripts use features newer than Python 3.9 (tomllib, removeprefix, is_relative_to and similar); each needs checking against the chosen minimum.
- 2026-12-14 user: Owner answered dot-q-cdcf0f120577a9a0 in his own words: upgrade Python on the target environments. So the guards keep requiring Python 3.14; the install must provide it on macOS, and a too-old python3 must be reported clearly instead of crashing.
