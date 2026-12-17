---
id: dot-xty
title: "Claude Code does not run the shell and commit guard hooks: they are not registered"
type: bug
status: closed
priority: 1
parent: null
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-13
closed: 2026-12-13
close_reason: "Merged in pull request 54 (owner approved, dot-q-acf71e3e5e15cc74) and applied with task claude:hooks: settings gained PreToolUse, other keys unchanged, doctor check reports current. Verified live: the shell guard refused a deletion probe in the coordinator's own running session. Stop reminder in a real session not separately verified."
---

Found 2026-12-13 while registering the ask-reminder hook. ~/.claude/settings.json had no hooks section at all (keys: autoMode, theme, tui), and no project or local settings file declares any. The scripts in agents/claude-hooks (block-dangerous-shell.sh with docket-owner.py; block-sensitive-commit.sh with lint-approval.py; branch-ticket.py; merge-approval.py) run for pi builds through the skills house-guard extension. For Claude Code sessions, which include every coordinator, nothing calls them. AGENTS.md at the dev root says Claude global hooks block bare rm, destructive git, pushes that are not a named feature branch and commits with secrets: that has not been true for Claude Code for an unknown time. What stopped risky coordinator commands today was the auto mode classifier and the agent's own rules.

## Acceptance
- [ ] Find when and why the registration was lost (the settings file is not tracked; check whether dotfiles ever installed it, and git history of any tracked template).
- [ ] PreToolUse registration for Bash (and the edit tools where a script expects them) restored in Claude user settings, from a tracked source in this repo so it cannot silently vanish again; task doctor checks it.
- [ ] Each script proven to fire in a scratch Claude session: one refused and one allowed command per script.
- [ ] AGENTS.md states what runs where (Claude Code, pi).
