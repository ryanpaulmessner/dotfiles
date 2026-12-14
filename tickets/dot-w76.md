---
id: dot-w76
title: "Shell guard: agents do not install or change Claude Code plugins"
type: feature
status: closed
priority: 2
parent: null
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-14
closed: 2026-12-14
close_reason: "Merged in pull request 79 (owner approved, dot-q-d850a1eb5fcd4d6a). Hook suite and task ci:run pass on a fresh checkout of master; the installed guard gives the expected verdict on 19 probe commands (7 refused, 12 allowed, hook input only). Not verified: no plugin command run for real, dialog not reproduced, pi guard not checked."
---

## Why
On 2026-12-14 a Claude Code plugin was installed at user scope while sessions were open. Claude Code then showed every open session a dialog offering to load it, and no setting suppresses that dialog. A session showing a dialog cannot receive messages: the dotfiles coordinator missed a finished build report for 90 minutes this way. Cause found by the skills repo (sk-oa3; report in the skills checkout under builds/sk-oa3/report.md). Proposed by the skills coordinator.

## What to build
1. The Bash guard refuses an agent running the claude plugin install, enable, update or uninstall commands, and the marketplace add form, with the message: leave plugin installs to the owner, with no sessions open.
2. One line in agents/dev-root/AGENTS.md under Environment: Claude Code plugins are installed only by the owner with no sessions open; never answer another session's dialog.

## Acceptance
- [ ] Each listed command is refused with that message, including inside wrappers the guard already walks; quoted text that merely mentions the command is allowed
- [ ] Read-only plugin commands (list) still run
- [ ] Hook tests cover refuse and allow; task ci:run passes
- [ ] The AGENTS.md line is added

## Ask first
Do not build before the owner answers the skills question sk-q-29d2348ae9b0e020: he is choosing between this guard and reproducing the dialog live first.

## Notes
- 2026-12-14 docket: Backlog: Created without an approved epic
- 2026-12-14 user: 2026-12-15: the owner answered the skills question sk-q-29d2348ae9b0e020: adopt the rule for agents, no live reproduction first. The Ask first item is settled; the ticket needs only the owner's Go.
