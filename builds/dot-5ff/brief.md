# Brief: dot-5ff

## This build
- Ticket: dot-5ff
- Coordinator: Herdr terminal t5cb
- Worktree: ~/dev/dotfiles-worktrees/dot-5ff-local-ci on chore/dot-5ff-local-ci
- Main checkout (ticket repo): ~/dev/dotfiles
- Build name (launch owner): dot-5ff-local-ci
- Base: 01165a3d00cce99c532522b04221b344dd04a497
- Report: ~/dev/dotfiles/builds/dot-5ff/report.md
- Test-session model: openai-codex/gpt-6.2-sol

## Goal
dotfiles has no GitHub-hosted workflow. Every check the hosted `ci.yml` ran is either covered by a local task (`task ci:run`, `task ci:hooks`, `task dot:leaks`, lefthook) or named as dropped with a reason.


## Read first
- `AGENTS.md` in the repo root ("Checks", "Git hooks", "Claude commit hook").
- The ticket: `docket show dot-5ff`.
- `.github/workflows/ci.yml` (jobs: secrets, yaml-lint, lua-formatting, lua-diagnotics, shell-lint, spelling, brewfile-lint, taskfile-lint, guard-tests, installation-test, editorconfig-lint).
- `taskfiles/ci.yml` and `Taskfile.dist.yml` (local `ci:*` tasks), and `lefthook.yml`.
- Precedent in docket: `docket show docket-dd0` in `~/dev/utils/docket` (read only).


## Tickets
dot-5ff

## Skills
No product code. Do the work as an inventory first: write a table in your report with one row per hosted job, giving the exact command it ran, the local task that already runs the same check (show where), and the action (covered / moved into which task / dropped and why). Only then edit. For each check you move, run the new local task and show it passing, and show it failing on a deliberately broken scratch copy where that is cheap. Revert the break. Strip inherited `GIT_*` from any scratch Git subprocess.


## Decisions already made
- Remove `.github/workflows/ci.yml`. Don't add any hosted job back.
- Branch protection: `gh api repos/rpmessner/dotfiles/branches/master/protection` returns "Branch not protected", so no required check names need changing. Recheck it once and record the result.
- A hosted-only check moves into a local task if it runs on this machine in seconds with tools the repo already installs (mise, brew or pacman). If it needs a tool the repo doesn't install, or only makes sense on a fresh runner (the installation-script test may be one), drop it and say why. Don't add new install dependencies without listing them in the report.
- Keep lefthook's commit-msg running `task ci:run`. If a moved check is slow (over about 10 s), put it in `ci:hooks` or a separate task rather than every commit, and say which.
- The commit guard protects `.github/workflows/`. When `git commit` is refused, don't work around it. Send the coordinator the refusal text, including the printed command and fingerprint, with `hc send`, and wait. The coordinator files the lint-approval question.


## Scope and boundaries
Allowed: deleting `.github/workflows/ci.yml`; `taskfiles/ci.yml`, `Taskfile.dist.yml`, `lefthook.yml` for moved checks; any lint config a moved check needs (for example codespell or editorconfig settings already in the repo); the `AGENTS.md` lines about hosted CI (for example "GitHub's full guard suite" and "CI adds a gitleaks history scan"). Off-limits: the guard scripts in `agents/claude-hooks/`, other `.github/` files, GitHub settings, other repos. Sibling: dot-1d0 has its PR open (154), changing `Taskfile.dist.yml` `docket:install`/`doctor`, `taskfiles/dotfiles.yml` and `AGENTS.md` near the docket-owner lines. Avoid those regions.


## Browser checks
None


## Design
None: nothing a user sees changes


## Done when
- The report holds the per-job inventory table, with the evidence for each moved check.
- `.github/workflows/ci.yml` is gone, and no other workflow runs on pull requests.
- AGENTS.md no longer describes hosted CI.
- Gates, in order: `task ci:run`, then `task ci:hooks`. Both pass. A `ci:hooks` skip line for node or the skills checkout is not a pass: report it.
- Small: yes.
- After the final commit, record the listed gates for the paths you touched: `(cd "~/dev/dotfiles" && python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate dot-5ff --gate '<command>')`. Repeat `--gate` in order, one per command, no secrets. It runs in ~/dev/dotfiles-worktrees/dot-5ff-local-ci. Report the exact command list and passing HEAD. If a gate fails, fix it and repeat at the new HEAD.
