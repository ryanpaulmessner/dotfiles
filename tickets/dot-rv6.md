---
id: dot-rv6
title: "Stop the shell guard refusing read-only pipes, scratch scripts and ticket text"
type: feature
status: closed
priority: 2
parent: null
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-16
closed: 2026-12-16
close_reason: "Merged as pull request 97 (b21502f) at the owner-approved head, after 174 guard tests and task ci:run passed on it merged with the new master. Live guard: read-only docket pipe, heredoc naming record folders, note text naming a command and a scratch literal write pass; 17 unsafe twins are refused. Not verified: macOS, pi."
---

## For you
Agents stop being refused for three harmless things: piping a read-only docket command into a script, running an inline script that writes only to the session's scratch folder, and writing ticket text that happens to mention a command or a record folder.

## Why now
You chose "Mechanical fixes" in docket question docket-q-b7a29bbe65677737 on 2026-12-16. The docket coordinator counted three false refusals in one day; this session hit two more (an inline script editing a scratch file, and a note file whose text named record folders). Each one costs a detour through a script file.

## Touches
The shell guard in `agents/claude-hooks` (`block-dangerous-shell.sh`, `docket-owner.py`) and its tests:

1. A read-only docket command (show, ls, ready, check, question show and the like) may feed a pipe.
2. An inline script (heredoc or `-c`) passes when every write destination the guard can see is under the session scratch folder. Anything it cannot place is still refused.
3. Text inside `--body` (and other message values such as `--reason`, `--ask`, note text) is data, not a command and not a write target.

A line in the `AGENTS.md` shell hook section.

## Leaves alone
Protection of owner records, approvals and docket's data folder. Owner flags and window actions. Merge, push, removal and role checks. Writes outside the scratch folder. The file-write guard for the Edit and Write tools.

## How to check
Hook tests, each red first: the five refused commands from the two coordinators' sessions now pass; the same shapes aimed at an owner record, the approvals folder or docket's data folder are still refused; a docket command that writes (hold, close, update) inside a pipe is treated as today; an owner flag inside `--body` text passes, the same flag as a real argument is refused. Then replay the five through the live guard after merge.

## Risk or cost
Medium. This loosens a guard that every agent on the machine runs through. The danger is a pipe or scratch-folder rule that also lets a write to an owner record through, so each loosened shape needs its still-refused twin in the tests.

## Visual change
No

## Notes
- 2026-12-16 docket: Backlog: Deferred by request
