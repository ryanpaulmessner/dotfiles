---
id: dot-jhv
title: "Adopt the skills factory file for dotfiles builds"
type: task
status: closed
priority: 3
parent: null
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-19
closed: 2026-12-19
close_reason: "Merged in PR 119 at the owner-approved head bf10d22; checks and ci:run passed. .factory/imports/house.yaml (skills sk-xr6.5) passes repo_factory.py --require on main: gates ci:run plus ci:hooks for hook changes, live files, public-repo leak scan, and claude:hooks only for registration changes."
stage: "end"
---

## For you
Every dotfiles build starts with this repo's own rules already in its brief: which checks to run, that the files are live, that the repo is public, and what to do after a hook change. They no longer depend on the coordinator remembering to add them each time.
## Why now
skills PR 209 (sk-xr6.5) merged on 2026-12-19. Each repo can now carry a factory file at `.factory/imports/house.yaml`, and dispatch's `launch.py` refuses to launch while that file is invalid. Without the file, nothing changes. The skills coordinator drafted one for dotfiles: skills `builds/sk-xr6.5/evidence/dotfiles-factory.yaml`, with notes in `evidence/notes.md` under "dotfiles".
## Touches
Add `.factory/imports/house.yaml` from the draft, with two corrections the coordinator checked against this repo:
- **Gates:** `task ci:run` and, when `agents/claude-hooks` changes, `task ci:hooks`. Drop the separate `task ci:fmt:check`: `ci:run` already runs `fmt:check` (`taskfiles/ci.yml`). Keep the line that a skip is not a pass. `ci:run` runs house-guard only for staged hook files, so builds that change hooks need `ci:hooks` for it.
- **Integrate note:** script edits under `agents/claude-hooks/` are live at merge, because `~/.claude/hooks` links to the repo files (confirmed after dot-xpw, dot-9iw and dot-mvx). Run `task claude:hooks`, `task doctor` and ask the owner to restart Claude Code only when `agents/claude-hooks.json` (the registrations) changes.

Also a one-line pointer in AGENTS.md if the factory file needs a mention there.
## Leaves alone
The skills factory itself, dispatch scripts and every other repo's file.
## How to check
`python3 ~/dev/utils/skills/skills/dispatch/scripts/repo_factory.py --require` passes in the main checkout. A test launch, prepared but not started, shows the notes in the brief. `task ci:run` passes.
## Risk or cost
Small, but an invalid file blocks every dotfiles launch. The check above has to pass before merge.
## Visual change
No

## Notes
- 2026-12-19 docket: Backlog: Created without an approved epic
