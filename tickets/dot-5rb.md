---
id: dot-5rb
title: "Fix two wrong refusals in the shell guards"
type: bug
status: closed
priority: 3
parent: null
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-23
closed: 2026-12-24
close_reason: "Merged and live. The original refusals no longer happen on this Mac, unclosed quotes are still refused, and task doctor passes."
---

## For you

Agents stop getting refused for harmless commands. On macOS, the message about deleting files names a command that exists. Writing a note that mentions a Git commit no longer trips the commit check.

## Why now

Both problems have stopped builds. The delete message tells agents to use `/usr/bin/rm`, which macOS doesn't have. The commit check refused two harmless commands on 22 December because the text being written to a file contained an apostrophe.

## Touches

- `agents/claude-hooks/block-dangerous-shell.sh`: the message names `/bin/rm` on macOS and `/usr/bin/rm` on Omarchy.
- `agents/dev-root/AGENTS.md`: the same correction in the shared instructions.
- `agents/claude-hooks/lint-approval.py` and `block-sensitive-commit.sh`: read text blocks passed to a command (heredocs) as text, not as commands. Use the `shfmt` parser the shell guard already uses.
- Tests for each case.

## Leaves alone

- Which deletes are allowed. `/bin/rm` already passes and is refused in the same cases as `/usr/bin/rm`.
- Lint approval, work email, secret and path checks on real commits.
- A command the guard cannot read is still refused, and so is a commit inside text that is fed to a shell.

## How to check

- On macOS, a refused `rm` names `/bin/rm`, and that command then works.
- Writing a file from a heredoc passes when its text has an apostrophe or a line starting with `git commit`.
- A real commit after such a heredoc is still checked. A commit with an unclosed quote, and a heredoc piped into a shell that commits, are still refused.
- `task ci:hooks` passes.

## Risk or cost

The commit check protects lint settings and secrets. A parsing mistake could let a real commit through unchecked, so the tests must cover commits before, after and inside heredocs.

## Visual change

No

## Details

Reproduced on master at ebb6d3b:

- `cat > n.md` with a quoted heredoc containing `git commit isn't run here` is refused with "Cannot verify docket lint approval" and "No closing quotation". `segments()` in `lint-approval.py` splits the whole command with `shlex`.
- The same heredoc without the apostrophe is refused with "The commit's target directory could not be determined". `block-sensitive-commit.sh` has its own `shlex` parser with the same flaw.
- Upstream master at e363a1c has neither fix.

## Notes
- 2026-12-23 docket: Backlog: Created without an approved epic
- 2026-12-23 user: Publish is waiting for system load to drop. Two timing-sensitive hook tests failed under load (recorded-asks, then stalled-go); both pass alone and neither hook is changed here.
