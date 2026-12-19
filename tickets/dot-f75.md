---
id: dot-f75
title: "Remove the home path from tracked build notes and docs, and check for it"
type: chore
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
close_reason: "Merged in PR 134: tracked files use ~ instead of the absolute home path, and a pre-commit and ci:run check refuses new ones."
stage: "end"
---

## For you
The public dotfiles repo no longer shows your home folder path, which contains your user name, in its build notes and docs. A check stops it from coming back.
## Why now
Found 2026-12-19: 24 tracked files carry the absolute home path (22 under `builds/`, 2 under `docs/`). They came from dispatch briefs, loop records and reports committed on 2026-12-12 and 2026-12-13, before skills' publish and records started rewriting it to `~` (about 2026-12-17). AGENTS.md says to keep user names and mount paths out of tracked files. Skills is doing the same for its own repo (sk-3du).
## Touches
- A one-time rewrite of the home prefix to `~` in every tracked file under `builds/`, `docs/`, `tickets/` and `notes/`, in one commit.
- A check in `task ci:run`, plus pre-commit through lefthook if it fits, that fails when a staged or tracked file contains an absolute home path (`/home/<name>/` or `/Users/<name>/`). The pattern goes in the check, not the user name itself. Prefer a `.gitleaks.toml` rule if gitleaks can express it.
## Leaves alone
Git history. Rewriting history isn't worth it for a user name.
## How to check
`git grep -lE '/(home|Users)/[a-z][a-z0-9_-]*/'` finds nothing outside the check's own test fixtures. Committing a file that contains a home path fails. `task ci:run` passes.
## Risk or cost
Small. Docs only, plus one check.
## Visual change
No

## Notes
- 2026-12-19 docket: Backlog: Created without an approved epic
