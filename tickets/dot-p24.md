---
id: dot-p24
title: "Let pre-push checks find Homebrew Python in a macOS terminal"
type: bug
status: closed
priority: 2
parent: null
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-21
closed: 2026-12-21
close_reason: "Merged in PR 15 (f7a27db): the CI tasks pick Python through hook-python.sh, so pushes from a macOS terminal with /usr/bin first on PATH pass the Python check."
---

## For you
A plain push of dotfiles from your own macOS terminal runs the pre-push checks instead of stopping at once with "Guard tests need Python 3.14 or newer".

## Why now
On 2026-12-21 your push of master failed before any check ran: your interactive shell finds the system Python 3.9 at /usr/bin/python3 first, while Homebrew's Python 3.15 is installed. Agents only pass because they put Homebrew first on PATH by hand.

## Touches
The ci:python:check precondition in the taskfiles, or the macOS PATH order in the shell config, whichever is the smaller fix. The guards' own hook-python.sh already prefers python3.14.

## Leaves alone
The guard scripts, Omarchy's system Python and the asdf tool versions.

## How to check
In a new macOS terminal, run task ci:push in the dotfiles checkout without changing PATH; the Python precondition passes.

## Risk or cost
Low. A PATH order change can affect other Python tools in the shell, so prefer the task-only fix if it is enough.

## Visual change
No

## Notes
- 2026-12-21 docket: Backlog: Created without an approved epic
