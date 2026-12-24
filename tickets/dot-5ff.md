---
id: dot-5ff
title: "Remove dotfiles' hosted GitHub CI; run its checks locally"
type: chore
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
close_reason: "Merged in PR 155 (owner approved). .github/workflows/ci.yml removed; hosted jobs are covered locally (dot:leaks, ci:yaml:lint, ci:fmt:check, ci:lua:lint, ci:shell:lint, ci:spelling:lint, ci:hooks) or moved into ci:run (ci:taskfile:lint, ci:installer:lint); Brewfile and EditorConfig jobs dropped as they could not fail. PR 155 showed no hosted checks. Gates passed at 77789c7."
stage: "end"
---

## For you

dotfiles pull requests stop depending on GitHub-hosted checks. Today every PR starts 11 hosted jobs (secret scan, YAML, Lua format and diagnostics, shell, spelling, Brewfile, Taskfile, guard tests, installation scripts, EditorConfig). While GitHub billing is failing, none of them start, and docket sends the PR back. After this change, dotfiles has no hosted workflow. Its checks run locally: at commit through lefthook, and at publish through the recorded gates. This matches what docket already did (docket-dd0, "no hosted workflows").

## Why now

On 2026-12-22, PR 154 (dot-1d0) was sent back because every hosted job was refused for billing ("recent account payments have failed or your spending limit needs to be increased"). The owner then wrote, on step dot-s-624536dd95e5bd1b: "i thought we were supposed to get rid of the heavy ci on dotfiles". The same billing refusal hit pull request 51 (dot-6el.18) on 2026-12-13. `closeout.py approved` checks GitHub's results, so PR 154 can't merge while those jobs fail.

## Touches

- `.github/workflows/ci.yml`: remove it, or cut it to nothing hosted.
- `Taskfile.dist.yml` / `taskfiles/*.yml` (`ci:run`, `ci:hooks` or a new local task): first list every hosted job and the local task that already covers it. Move any check that is only hosted (for example spelling, Brewfile, EditorConfig, Lua diagnostics, the installation-script test) into a local task, or name it as dropped with a reason. Keep the gitleaks history scan local (`task dot:leaks`).
- The `AGENTS.md` lines under "Checks" and "Git hooks" that mention GitHub ("GitHub's full guard suite", "CI adds a gitleaks history scan").
- `.github/workflows/` is protected by the commit guard (`lint-approval.py`). The commit needs an owner-accepted lint approval question, filed by the coordinator.

## Leaves alone

lefthook's pre-commit and commit-msg hooks, except for adding a moved check. The guard scripts themselves. Branch protection settings on GitHub (read with `gh api` only, and say what they require). Other repos.

## How to check

The PR adds no hosted check run: `gh pr checks` shows none (or none failing). For each removed hosted job, the PR body names the local task that now runs it, or says why it was dropped. `task ci:run` and `task ci:hooks` pass. If branch protection requires a removed check name, the build says so and stops, because that is an owner setting.

## Risk or cost

Small. Checks that exist only on GitHub stop running unless they move into a local task, so the inventory step matters. macOS-only checks then run only on the Mac. Two-way: restoring the workflow file brings hosted checks back.

## Visual change

No

## Notes
- 2026-12-22 docket: Backlog: Created without an approved epic
- 2026-12-22 user: Correction: the commit guard (lint-approval.py) applies only to the docket repo (is_docket checks the prefix), so deleting .github/workflows/ci.yml in dotfiles needs no owner lint approval.
