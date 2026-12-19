---
id: dot-l7a
title: "Keep version-manager shims behind cargo on the Mac recheck agent PATH"
type: bug
status: closed
priority: 2
parent: null
blocked_by: []
related: ["dot-n2g"]
supersedes: []
discovered_from: null
labels: []
created: 2026-12-18
closed: 2026-12-18
close_reason: "Merged in PR 112 at the owner-approved head e752e4e; checks, task ci:run and ci:fmt:check passed. Port of work Mac fork 05010ce: the launchd agent PATH skips shim folders and puts ~/.cargo/bin and ~/.local/bin first; the two PATH tests failed before and pass after. macOS behaviour was checked on a real Mac by the fork coordinator."
---

## For you
On any Mac, the recheck watcher's launchd agent finds the real `docket` and `hc` even when a version-manager shim would otherwise come first on its PATH. That is the same failure that left the desktop watcher reading nothing until PR 108.
## Why now
The work Mac's dotfiles coordinator found and fixed this in its fork on 2026-12-18 (fork commit 05010ce, dot-j7b) while taking upstream through 5203a03, and sent it upstream to consider. Confirmed in upstream `services/dispatch-recheck/service.sh`: `agent_path` puts the folder of whatever `command -v` finds first, and lists the asdf shims before `~/.cargo/bin`.
## Touches
Port fork commit 05010ce (ryanpaulmessner/dotfiles, readable with `gh api`), which shares history with upstream through 5203a03:
- `services/dispatch-recheck/service.sh` `agent_path`: skip `command -v` results under `*/shims/*`, and list `$HOME/.cargo/bin` and `$HOME/.local/bin` before Homebrew and the shim folder.
- `services/dispatch-recheck/test_service.py`: `test_docket_from_a_version_manager_shim_is_not_used`, `test_cargo_and_local_bin_precede_version_manager_shims`, and `test_plutil_rejection_stops_before_bootstrap` (the upstream fixture PATH had no plutil, so the lint branch never ran).
## Leaves alone
The systemd unit (its PATH is fixed since PR 108), recheck.py, and the fork itself.
## How to check
The three tests fail before the port and pass after. `task ci:run` and `task ci:fmt:check` pass.
## Risk or cost
Small: about 4 lines plus tests, and macOS only. The fork already checked launchctl parsing, bootstrap and bootout order, and bash 3.2 on a real Mac.
## Visual change
No

## Notes
- 2026-12-18 docket: Backlog: Created without an approved epic
