---
id: dot-92g
title: "Doctor checks the installed hc against dispatch's contract"
type: task
status: closed
priority: 2
parent: null
blocked_by: ["sk-d0k"]
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-19
closed: 2026-12-19
close_reason: "Merged in PR 143; doctor runs the hc contract check"
stage: "end"
---

## For you
`task doctor` tells you when the installed Herdr core (hc) no longer matches what dispatch's build scripts expect, so an hc upgrade that breaks builds shows up as a failed check with the contract script's message.

## Why now
Skills sk-d0k adds skills/dispatch/scripts/hc-contract.py and pins hc 0.1.23; the skills coordinator asked dotfiles to run it after Herdr upgrades (2026-12-19). Dotfiles has no Herdr upgrade step: taskfiles/pacman.yml only installs herdr-app and herdr-core when missing, and upgrades come from omarchy or the system package manager. So the check runs where dotfiles inspects live tools: doctor, plus once right after pacman.yml's first install.

## Touches
Taskfile.dist.yml doctor (a Herdr section: run python3 "$HOME/dev/utils/skills/skills/dispatch/scripts/hc-contract.py" when hc is on PATH; a nonzero exit is a failed check that prints its output; a missing script is a skip line naming the skills checkout). taskfiles/pacman.yml: run it after installing Herdr. A test if the repo has doctor tests for similar checks.

## Leaves alone
How Herdr is installed or upgraded, the skills repo, live Herdr config.

## How to check
With a stub hc-contract.py exiting 0, doctor shows the check passing; exiting 1, doctor shows it failing with the script's output and counts a failure; with the script absent, doctor prints one skip line. ci:run passes.

## Risk or cost
Low. Doctor already fails on live mismatches; this adds one.

## Visual change
No

## Notes
Blocked by skills sk-d0k (adds the script). Standalone: no open epic fits.
- 2026-12-19 docket: Backlog: Created without an approved epic
- 2026-12-19 user: Skills filed the hc-contract.py wait flake in skills (the shell's reply can end the expected 1s timeout early); until that fix lands, doctor may rarely show a false Herdr contract failure. dot-92g proceeds unchanged.
