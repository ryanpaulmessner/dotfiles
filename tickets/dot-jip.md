---
id: dot-jip
title: "Register the house shell guard for Codex sessions"
type: task
status: closed
priority: 2
parent: null
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-19
closed: 2026-12-19
close_reason: "Merged in PR 127: task codex:hooks registers and trusts the two house shell guards in Codex (install, sync), doctor checks them. Owner runs the task (step filed)."
stage: "end"
---

## For you
Codex sessions get the same shell guard as Claude Code and Pi: bare `rm`, destructive Git, pushes to main, docket owner records and so on are refused. Today Codex sessions run with no house guard.
## Why now
The skills coordinator reported on 2026-12-19 that nothing in `~/.codex` wires `~/.claude/hooks`. Skills sk-i4k.6 showed that Codex 0.178 runs `block-dangerous-shell.sh` as a PreToolUse hook: matcher `^Bash$`, Claude-compatible input, and exit 2 blocks. Skills wires it per call only for SkillOpt scratch runs (skills PR 221).
## Touches
- A tracked Codex hooks fragment in dotfiles that registers `agents/claude-hooks/block-dangerous-shell.sh` and `block-sensitive-commit.sh` for Bash. Codex reads it from user `hooks.json`, from a trusted project's `.codex/hooks.json`, or from inline `-c` config. Pick the user-level file, matching `task claude:hooks`.
- A `task codex:hooks` step, added to `install` and `sync`, that merges only the fragment's entries.
- A `task doctor` drift check.
- One line in AGENTS.md "Agent hooks".
## Leaves alone
`apply_patch` edits. They arrive as patch text, so `block-file-write.py` can't judge them, and that stays a documented gap. Also Claude Code's and Pi's registrations, and the skills repo.
## How to check
In a scratch Codex session, `rm x` and `git push origin main` are refused and `ls` runs. `task doctor` reports drift when the entry is removed. `task ci:run` passes.
## Risk or cost
Codex fails open when a hook command can't run, unlike Claude Code. So the doctor check, plus a check that `hook-python.sh` resolves, is the only safeguard against a silent gap. This changes live `~/.codex` config through the task, not through a build. The build only writes the fragment and the task, and the owner or coordinator runs the task after merge.
## Visual change
No

## Notes
- 2026-12-19 docket: Backlog: Created without an approved epic
- 2026-12-19 user: 2026-12-19T12:38:18-05:00 owner answer dot-q-4365e3373d3c4054: A, the install task records trust for the two guard hooks via Codex's app-server.
