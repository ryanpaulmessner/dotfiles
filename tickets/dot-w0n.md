---
id: dot-w0n
title: "Stop hook's stale-hold and unread-report checks are silently dead"
type: bug
status: closed
priority: 1
parent: null
blocked_by: []
related: ["dot-aut","dot-zjd"]
supersedes: []
discovered_from: null
labels: []
created: 2026-12-15
closed: 2026-12-15
close_reason: "Merged in pull request 90 (owner approved at head 799295a). Main checkout synced; the wake-up script started with the hook's new flags returns its JSON from the main checkout (it immediately listed this ticket's own report as unread, which the dead check could not have); hook suite (125 tests) and task ci:run pass on a fresh checkout of master. Not verified: an unread report or stale hold blocking a live coordinator's turn end."
---

## For you
Coordinators are reminded again when a hold has gone stale or a build's report is sitting unread. Right now that half of the end-of-turn reminder never fires, on any coordinator, and nothing says so on screen.
## Why now
Found by the docket coordinator on 2026-12-15 and reproduced here. It broke when the skills repo's wake-up script started importing a helper from its own folder (skills change sk-e4y); the hook starts that script in a mode that hides the script's folder, so the import fails. The hook only prints one line on stderr and lets the turn end. A missed build report already cost 90 minutes once this week.
## Touches
agents/claude-hooks/stalled-go.py (how it starts the skills script) and its tests, which gain one test that runs the real script from the skills checkout, skipped with a clear message when that checkout is absent.
## Leaves alone
The skills script itself, the other hooks, the registered hook commands, the stalled-ticket half of the reminder (it works).
## How to check
In a docket repo, the hook's call of the real wake-up script returns its JSON, not an import error. With a stale hold or an unread report present, a coordinator's turn end is blocked with that finding. The new test fails on today's code and passes after.
## Risk or cost
Starting the script without full isolation lets it import from its own folder, which is the skills checkout the hook already trusts. Reminders that were silent will start appearing for every coordinator, including the global one.
## Visual change
No

## Evidence
Run from the dotfiles main checkout: python3 -I on the installed dispatch go-state.py ends in ModuleNotFoundError: No module named 'house_toml'. stalled-go.py runs it as [sys.executable, '-I', script]; -I implies -P, which drops the script's folder from the import path. The hook then logs 'go-state.py check unavailable.' and exits 0. Its tests use a stand-in script, so they pass.

## Also noted, not part of this ticket
From the same review: the two shell guards start Python twice per command and call docket through the mise shim (about 4 ms extra per start). Small; file separately if wanted.

## Notes
- 2026-12-15 docket: Backlog: Created without an approved epic
