---
id: dot-fhe
title: "Give the recheck watcher time to finish a pass when it stops"
type: chore
status: in_progress
priority: 3
parent: null
blocked_by: []
related: ["dot-n2g"]
supersedes: []
discovered_from: null
labels: []
created: 2026-12-18
closed: null
close_reason: null
---

## For you
Restarting or stopping the recheck watcher on this desktop lets it finish what it is doing instead of being killed partway through a pass.
## Why now
On 2026-12-18 the live service was SIGKILLed on a restart (journal 13:35:53: stop-sigterm timed out, status=9/KILL). Omarchy's user manager gives services 2 seconds to stop (DefaultTimeoutStopUSec=2s). skills sk-y8q (building) makes recheck.py exit at once between passes but finish a pass in progress first, and a pass makes several docket and hc calls per repo, which can take longer than 2 seconds.
## Touches
`services/dispatch-recheck/dispatch-recheck.service`: add `TimeoutStopSec=30`. `services/dispatch-recheck/test_service.py`: assert it. After merge, you rerun `task dot:dispatch-recheck-enable` once.
## Leaves alone
recheck.py (skills sk-y8q), the macOS launchd agent (launchd already waits about 20 seconds before SIGKILL), other units, and Omarchy's global default.
## How to check
`systemctl --user show dispatch-recheck.service -p TimeoutStopUSec` prints 30s. After sk-y8q is installed, `systemctl --user restart dispatch-recheck.service` leaves no "stop-sigterm timed out" line in `journalctl --user -u dispatch-recheck.service`.
## Risk or cost
One line. A truly hung watcher takes up to 30 seconds to stop instead of 2.
## Visual change
No

## Notes
- 2026-12-18 docket: Backlog: Created without an approved epic
