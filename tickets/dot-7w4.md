---
id: dot-7w4
title: "coord: one shell command starts or focuses a repo's coordinator"
type: feature
status: closed
priority: 2
parent: null
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-13
closed: 2026-12-13
close_reason: "coord calls coordinator-start --focus for the current repo, a docket repo name or a path; tested with a stand-in launcher; the foreman coord was already gone from tracked files."
---

Owner, 2026-12-13: 'foreman had a coord shortcut to start its main coordinator, let's adopt that and disable whatever we had for foreman'.

The old coord function (foreman units plus an airmux layout) was removed from the repo in ed5ffcc; nothing of it remains in tracked files. The foreman user units still exist on disk, disabled and inactive.

## Acceptance
- [ ] coord with no argument starts or focuses the coordinator for the repo of the current folder; coord <name> takes a configured docket repo by folder name (coord docket); coord <path> takes a path.
- [ ] It only calls coordinator-start --focus (skills script, linked into ~/.local/bin); no launch logic of its own.
- [ ] Unknown name: lists the configured names and returns non-zero. Launcher missing: says so.
- [ ] No foreman unit is started by any shell function or alias in this repo.
