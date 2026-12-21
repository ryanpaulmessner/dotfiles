---
id: dot-j7b
title: "Run the dispatch recheck watcher as a launchd agent on this Mac"
type: feature
status: closed
priority: 2
parent: null
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-18
closed: 2026-12-21
close_reason: "Merged in PR 12 (1187781). The recheck watcher from sk-r2u is installed and the owner enabled it: launchd runs dotfiles.dispatch-recheck and task doctor reports it running."
---

## For you
On this Mac, the dispatch recheck watcher runs as a launchd agent, so coordinators get rechecked without anyone nudging them. You get the enable output and doctor result.

## Why now
Forwarded on 2026-12-18 by the rpmessner desktop coordinator at your request. Upstream rpmessner/dotfiles d88640e adds the watcher service: PR 107 (services/dispatch-recheck/: launchd agent template, service.sh, task dot:dispatch-recheck-enable and a task doctor check), PR 108 (the unit sets its own PATH because a stale mise shim for docket shadowed ~/.cargo/bin/docket on the desktop) and PR 106 (guard fallback protects the newer docket records). This fork master is 16 commits behind d88640e. The launchd half was tested only with stubs upstream, so this is its first real run.

## Touches
Usual upstream-sync pull request taking upstream through at least d88640e, recording adopted, adapted or left out. Mac fixes in this fork where launchd needs them: launchctl list parsing, bootstrap and bootout, plutil, bash 3.2. Each fix reported upstream as a note to the desktop coordinator. Render checks: the agent PATH finds this Mac docket (~/.cargo/bin/docket) and hc (~/.local/bin/hc) with no shim ahead of them, and Python is /opt/homebrew/bin/python3.14. No machine paths in tracked files.

## Leaves alone
Work Git identity, local overrides, other repos, running coordinators. The skills side: recheck.py is installed by the work skills coordinator, and enabling waits for its confirmation (the enable task refuses without it).

## How to check
After merge and that confirmation, from a terminal in the logged-in desktop session (not SSH): task dot:dispatch-recheck-enable prints Loaded dotfiles.dispatch-recheck; launchctl list dotfiles.dispatch-recheck shows a PID; ~/Library/Logs/dispatch-recheck.log has no errors; ~/.local/state/dispatch/recheck/ gains a .lock file per repo with a live coordinator; task doctor shows the agent running. Report that output to the owner.

## Risk or cost
Medium. A user agent that runs docket reads in the background on every login; a wrong PATH makes it read a stale docket. The enable step may need to be an owner step if it must run in the GUI session.

## Visual change
No

## Notes
- 2026-12-18 docket: Backlog: Created without an approved epic
