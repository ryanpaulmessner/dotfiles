---
id: dot-9zk
title: "Track the Pi harness settings in dotfiles"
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
close_reason: "Merged in PR 118 at the owner-approved head 8a3f16e; checks, ci:run and ci:fmt:check passed. agents/pi/settings.json holds the five owned Pi keys; task pi:settings (in dot:install and dot:sync) merges them keeping packages and Pi state, and doctor reports drift. On main after merge, pi-settings.py --check prints current against the live file. Packages stay with dot-wzh."
stage: "end"
---

## For you
Your Pi harness setup (default model and provider, theme, startup and the package list) is in dotfiles. A new or rebuilt machine gets the same Pi as this desktop, and changes to it go through a pull request.
## Why now
Skills is charting map sk-52z, "Chart a map for the Pi harness setup, aimed at build speed" (linked to map sk-0kq), on the owner's instruction. The skills coordinator asked dotfiles to file its side on 2026-12-19. **Waits on sk-52z's destination: no settings change before then.**

Today `~/.pi/agent/settings.json` is a plain untracked file. Its keys are `defaultModel`, `defaultProvider`, `theme`, `quietStartup`, `collapseChangelog`, `packages`, and the state Pi writes itself: `lastChangelogVersion` and `extensionChangelogVersions`.
## Touches
To be set by the map. Likely shape:
- A tracked house file in dotfiles, plus a merge or link step under `task`, so Pi's self-written state stays out of the repo (see "Tool state written through a `~/.config/<tool>` symlink lands in the repo" in AGENTS.md).
- A `task doctor` drift check.
- Machine-specific values go in an untracked local file.
## Leaves alone
The package installs themselves (separate ticket). The live file, until this ticket is built. The skills repo.
## How to check
To be set with the map. At minimum: on a fresh home, the task reproduces this desktop's settings without its changelog state, and `task doctor` reports drift.
## Risk or cost
Small, but live: Pi reads this file on every build launch.
## Visual change
No

## Notes
- 2026-12-19 docket: Backlog: Created without an approved epic
- 2026-12-19 user: 2026-12-19: skills map sk-52z's destination is set (owner answer sk-q-29490b1c04068cf4). The skills coordinator says this ticket is no longer waiting: it can be built once it has Go. Today's settings values are the starting point; the package list is dot-wzh's.
