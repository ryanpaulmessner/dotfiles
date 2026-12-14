---
id: dot-7zo.18
title: "Track devserve's apps.toml in dotfiles"
type: task
status: closed
priority: 2
parent: dot-7zo
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-13
closed: 2026-12-13
close_reason: "config/devserve/apps.toml tracks the We Go Next entry with home-relative paths; devserve loads it; linked at ~/.config/devserve after merge."
---

## Why
Requested by the skills coordinator, owner-approved in skills question sk-q-c5ef08f8e0260d98 (2026-12-13): the app registry for worktree previews lives in dotfiles and is linked like other tool config. Spec: skills docs/specs/devserve.md decision 2.

## Acceptance
- [ ] `config/devserve/apps.toml` holds the We Go Next entry only (the GW2 entry waits for that repo's first commit)
- [ ] No user name or absolute home path in the tracked file: paths are written home-relative, which needs devserve to expand them (skills side, asked 2026-12-13)
- [ ] The env file it points at stays outside git
- [ ] Linked at ~/.config/devserve (the folder does not exist today, so nothing is replaced); on Omarchy's per-platform list if needed
- [ ] The skills coordinator confirms a real `devserve up` from a We Go Next worktree

## Blocked on
devserve reads `path` and `env_file` literally today (no home expansion), so a portable file cannot work yet.

## Notes
- 2026-12-13 user: 2026-12-13: skills side is round 2 of sk-9ro.5 (leading ~ and $HOME expand in path and env_file); the skills coordinator will say when merged. Open with the owner: whether naming the We Go Next project and its folder in the public dotfiles repo is acceptable.
- 2026-12-13 user: 2026-12-13: owner set Go. The naming question is closed by a fact: the project name and its folder are already in this public repo (agents/dev-root/AGENTS.md and several tickets). Only blocker left: devserve does not yet expand ~ (checked the installed script); waiting for the skills coordinator's word on sk-9ro.5 round 2.
- 2026-12-13 user: 2026-12-13: skills coordinator ran devserve up from a We Go Next worktree against the linked file: preview on port 4120, running; four pages returned 200.
