---
id: dot-41l
title: "Take upstream guard, Pi and Codex updates"
type: task
status: closed
priority: 2
parent: null
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-22
closed: 2026-12-22
close_reason: "Merged and installed. The Codex guards are registered and trusted, the Pi settings match, and task doctor passes on the Mac."
---

## For you
This Mac gets upstream's December guard fixes, a shell guard for Codex sessions, and Pi settings tracked in dotfiles, without losing the Pi packages and theme it uses now.

## Why now
Upstream has about 45 code and docs commits from 2026-12-18 to 2026-12-22 that this fork lacks. Several fix guards that refuse harmless commands or stall under load. Upstream also says Codex sessions run with no house guard until its new hook is installed.

## Touches
One merge of upstream master at d80263d, with these adjustments:
- Pi: a macOS version of the tracked settings that keeps the Mac's packages, theme and skills checkout path, following the `.mac.json` pattern used for Herdr.
- Skills path: the new house-guard and Herdr contract checks find the skills checkout on macOS instead of skipping.
- Conflicts: AGENTS.md, the shell guard, `docket-owner.py`, their two test files, the shared dev instructions and `taskfiles/ci.yml`. Fork fixes stay, including the contract declaration, the Python version check, linked repos, owner-chat rules and the Git checks.

## Leaves alone
Merge approval. Upstream lets some pull requests merge without the owner's Approve (ticket-only changes, and personal or prototyping projects). This merge keeps the guard refusing those. Allowing them is a separate owner decision.

## How to check
All guard, hook, Pi, Codex and Herdr contract tests pass on macOS. In a scratch home, the Pi settings task keeps the Mac's package list and theme. Merge approval tests still refuse a pull request without the owner's Approve. `task doctor` passes after install.

## Risk or cost
Medium. The guard conflicts are in security checks, so each needs a test from both sides. The Codex step changes Codex's own hook settings, and the Pi step changes its live settings, so back up both files first.

## Visual change
No

## Notes
- 2026-12-22 docket: Backlog: Created without an approved epic
