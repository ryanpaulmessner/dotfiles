# dot-f75 report

Worktree: `~/dev/dotfiles-home-path` on `chore/dot-f75-home-path`. Not pushed, no PR, no merge, no tickets changed, no child sessions started.

## Summary
- `984da1c` rewrites the absolute home prefix to `~/` in 28 tracked files, with `<user>` for two example paths in an edited Hammerspoon doc. Git history is untouched.
- `292334e` merges master (e992009, includes dot-nnx's codex broken-pipe fix). Merge only, as directed.
- `15e07b7` adds `scripts/check_home_paths.py` (reads added lines of the staged diff) with tests `scripts/test_check_home_paths.py`. Wired into `taskfiles/ci.yml` (`home-paths:test`, `home-paths:check`, both in `ci:run`) and `lefthook.yml` pre-commit.
- Gate: `nice -n 19 task --concurrency 4 ci:run` → `✅ All CI checks passed` at HEAD `15e07b7…`. `git status --short` clean.

## Evidence
- Seam 1 (staged `/home/<name>/` or `/Users/<name>/` fails and names file and line): written red first, failed with exit 2 (script missing). Green after: `b.md:2: absolute home path ...`, exit 1.
- Seam 2 (`~/dev/x`, `$HOME/dev/x`, `/home/`, `/usr/share`, `/tmp/claude-1000/...`, a `/tmp` path with a `home/config` folder inside, `/home/linuxbrew/…` pass): green.
- Seam 3, `git grep -lE '/(home|Users)/[a-z][a-z0-9_-]*/'`, leaves 5 files, all expected:
  - `builds/dot-ttt.32/report.md`, `report-r2.md`: a `/tmp` path with a `home/config` folder (a tmp path, not a home path; the check exempts it).
  - `config/zsh/brew.zsh`: `/home/linuxbrew/` (system prefix, allowlisted; live config, left unchanged).
  - `scripts/check_home_paths.py`, `scripts/test_check_home_paths.py`: the check's own source and fixtures.
- Gate-recording: `closeout.py gate dot-f75 --gate 'nice -n 19 task --concurrency 4 ci:run'` → `gates chore/dot-f75-home-path: ok`.

## Review (code-review, run in this session, no subagents)
- Standards: stdlib `unittest`, same shape as other `scripts/test_*.py`. Test fixtures are built from pieces so the test file doesn't contain the pattern it checks.
- Spec: all three seams met; check runs in `ci:run` (commit-msg) and in pre-commit.
- Risk, persistence/wire/public API/concurrency: none touched. Gitleaks rule rejected on purpose: CI's secrets job scans full history, so every historical hit would need a baseline entry.
- Fixed: the first diff parse assumed a `b/` prefix, but `diff.mnemonicPrefix` gives `i/`. Prefixes are now pinned on the command line.
- Open, low: git C-quotes header paths with control characters or quotes (`+++ "b/…"`). Those files are skipped (fail open), not misreported. Not fixed; rare.
- Judgment call to confirm: the allowlist (`linuxbrew`, `Shared`) and the lowercase-name pattern (matches the brief; `/Users/Guest/` and `/Users/YOUR_USERNAME/` in vendored Hammerspoon docs are not flagged).

## Flake note
Before the merge, `ci:codex-hooks:test` failed under `ci:run` with `[Errno 32] Broken pipe`. Reproduced with six parallel runs of the untouched test. Coordinator said dot-nnx already fixes it; after the merge, the gate passes. No changes to `scripts/codex-hooks.py` from this build.

## Remaining work
None for this brief. Coordinator to publish `chore/dot-f75-home-path` and open the PR.

## Try it
Not user-facing. No preview or walkthrough.
