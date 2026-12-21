---
id: dot-yrj
title: "Shell guard recurses forever on a backtick after < or > in quoted text"
type: bug
status: closed
priority: 2
parent: null
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-20
closed: 2026-12-20
close_reason: "Merged in PR 148: the shell guard no longer recurses on a backtick after < or > in quoted text"
stage: "end"
---

## For you

Read-only commands such as an `rg` search are refused with "Owner action or unclear target" when a quoted argument puts a backtick right after `<` or `>`. Two examples are the pattern text archives `archive/<branch>` and then `python3 "$D/launch.py" go <ticket>`. The skills build sk-xr6.33 hit this, and so did filing this ticket.

The cause is in `check()` in `agents/claude-hooks/docket-owner.py`. shlex joins the `>` and the backtick into one token. That token doesn't fully match the separator class, so it is treated as a word, and because it contains a backtick, `check()` recurses into it. Lexing it again gives the same token, so the recursion never ends. The resulting `RecursionError` falls through to the generic refusal.

After the fix, these commands pass the guard, and a real command substitution in a redirect target is still checked.

Repro: `scratchpad/cmd.txt` and `scratchpad/repro.py` in the dotfiles coordinator's private scratchpad. The three lines that contain `<...>` followed by a backtick fail with RecursionError; the plain lines pass.

## How to check

`python3 agents/claude-hooks/test_dangerous_shell.py` gains cases that pass the guard: an rg search whose single-quoted pattern holds archives `archive/<branch>`, one whose pattern holds then `python3 "$D/launch.py" go <ticket>`, and the full sk-xr6.33 command from skills' builds/sk-xr6.33/report.md. A test asserts that no case returns through a RecursionError. The existing owner-record and command-substitution refusals still pass, and `task ci:hooks` is green.

## Visual change

No

## Notes
- 2026-12-20 docket: Backlog: Created without an approved epic
