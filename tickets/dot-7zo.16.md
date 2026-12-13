---
id: dot-7zo.16
title: "Merge approval hook: quoted or split spellings of gh pr merge slip past it"
type: bug
status: closed
priority: 1
parent: dot-7zo
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-13
closed: 2026-12-13
close_reason: "Both layers tokenise before dispatch (pull request 29); docket's verify-merge runner reports 0 discrepancies against the live hooks, re-run 2026-12-13."
---

## Problem
Found by docket's formal check of the merge rule (docket-dnc.13, 2026-12-13). The rule holds for the plain command, but both dispatch layers look for the raw text before shell word joining, so a command whose words are split by quotes or a line continuation is never checked.

Reproduce (inert: the runner feeds these as test input, it runs no merge):
python3 ~/dev/utils/docket/.agents/skills/verify-merge/verify-merge.py ~/dev/dotfiles/agents/claude-hooks ~/dev/utils/skills/pi/house-guard/index.ts
Six unsafe allowances, in two groups:
1. The Python check's own dispatch misses a split word in the subcommand (pr written with quotes inside it): allowed by Python, the shell wrapper and pi.
2. The shell wrapper's substring test misses a split word in merge (quotes inside it, or a backslash-newline inside it): Python alone denies, but the wrapper never calls it, so the wrapper and pi allow.

## Acceptance
- [ ] Both layers decide on shell-tokenised words, not raw text; anything that could be a gh pr merge after word joining reaches the approval check, and what cannot be parsed is refused
- [ ] The runner above exits 0 against the fixed hooks (the four conservative denials may stay)
- [ ] House-guard tests in the skills repo gain these spellings if pi has its own copy of any logic; if pi only calls the hooks, say so
- [ ] Existing allowed forms still work: a real approved merge goes through
