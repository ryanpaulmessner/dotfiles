---
id: dot-vtb
title: "Refresh the dotfiles fork and retire legacy coordinator support"
type: chore
status: deferred
priority: 1
parent: null
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-17
closed: null
close_reason: null
---

## For you
Keep the work setup current with upstream and use Docket and Herdr for coordination.
## Why now
The fork retains an obsolete launcher and the Mac shell guard fails to recognize quoted messages with the installed parser.
## Touches
Review upstream changes, remove the retired coordinator alias and tracker fallback, and verify shell hooks with the supported tools on macOS. Record what was adopted, adapted or omitted.
## Leaves alone
Work Git identity, local overrides, standalone terminal helpers, other checkouts, running sessions and installed configuration.
## How to check
Compare branch history and the fork delta. Run both CI tasks, Docket checks, shell startup and the matching skills guard suite in isolation. Check literal messages and refusal cases with both parser formats.
## Risk or cost
Shell aliases and shared guards affect future sessions. Review the branch and verify the hook installation separately before switching launchers.
## Visual change
No

## Notes
- 2026-12-17 docket: Backlog: Created without an approved epic
