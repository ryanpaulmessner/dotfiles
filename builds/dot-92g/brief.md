# Brief: dot-92g

## This build
- Ticket: dot-92g
- Coordinator: Herdr terminal t2j8
- Worktree: ~/dev/dotfiles-hc-contract-doctor on feat/dot-92g-hc-contract-doctor
- Main checkout (ticket repo): ~/dev/dotfiles
- Build name (launch owner): dotfiles-hc-contract-doctor
- Base: 2e671a4098e8b9ef7c3b99afb41a976923322c41
- Report: ~/dev/dotfiles/builds/dot-92g/report.md
- Test-session model: openai-codex/gpt-6.2-sol

## Goal
`task doctor` runs dispatch's Herdr contract check when `hc` is on PATH and counts a failure, printing the script's output, when it exits nonzero. The Herdr install step in `taskfiles/pacman.yml` runs it once right after a fresh install.


## Read first
- `AGENTS.md` (this repo): "Herdr" and "Checks".
- Ticket dot-92g: `docket show dot-92g` in the main checkout (Touches, How to check).
- `Taskfile.dist.yml` `doctor` (the `FAILURES` counter; the Dispatch Recheck Service section is the shape to follow) and `taskfiles/pacman.yml` (the Herdr install `cmd`).
- The script (read only): `~/dev/utils/skills/skills/dispatch/scripts/hc-contract.py`. It takes no arguments, starts and removes a throwaway hc terminal, prints one line, exits 0 on pass and nonzero on failure.


## Tickets
dot-92g

## Skills
`tdd` at doctor's output seam, red first. Use `SKILLS_DIR` (default `$HOME/dev/utils/skills`, as `ci:hooks` does) so a test can point at a stub checkout:
1. Stub script exiting 0 with output → doctor shows a passing Herdr contract line.
2. Stub exiting 1 with output → doctor shows a failed line including the script's output and `FAILURES` increments.
3. Script missing → exactly one skip line naming the skills checkout; no failure.
4. `hc` not on PATH → skip line; the script isn't run.
If the repo has no harness for doctor sections, put the logic in a small script under `scripts/` (like `scripts/postgres-role.sh doctor`) and test that script; keep doctor's call to one line.


## Decisions already made
- Doctor runs the check, not an upgrade hook: dotfiles has no Herdr upgrade step.
- In pacman.yml run it only in the branch that just installed Herdr; a failure there prints the output but doesn't stop the install.
- Known: in one manual run today the script failed once with "hc wait: expected a timeout on the live terminal" and passed on the next run. Don't retry or mask it; print what the script says. The coordinator has told skills.


## Scope and boundaries
- Allowed: `Taskfile.dist.yml`, `taskfiles/pacman.yml`, a new `scripts/` helper and its test, CI wiring for that test in `taskfiles/` if needed.
- Off limits: the skills repo, live Herdr config, `task dot:symlink`/`install`/`sync`, running `task doctor` against live state for the gate (manual runs to look are fine).
- Sibling: dot-23l may run in `agents/claude-hooks/block-sensitive-commit.sh`; no overlap.


## Browser checks
None


## Design
None: nothing a user sees changes.


## Done when
- Seams 1–4 tested, failing before the change.
- Gates, in order, from the worktree root:
  1. `nice -n 19 task --concurrency 4 ci:run` → `All CI checks passed`
- `git status --short` clean after commit.
- After the final commit, record the listed gates for the paths you touched: `(cd "~/dev/dotfiles" && python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate dot-92g --gate '<command>')`. Repeat `--gate` in order, one per command, no secrets. It runs in ~/dev/dotfiles-hc-contract-doctor. Report the exact command list and passing HEAD. If a gate fails, fix it and repeat at the new HEAD.
