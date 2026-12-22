# dot-zhq: task doctor prints only its results

## Summary
- `Taskfile.dist.yml` `doctor` task now has `silent: true`, the same form the repo already uses on other tasks. Task no longer echoes the 170-line script before the checks run.
- No change to the checks, their order, or the exit status. Only Task's command echo is suppressed.
- Commit: `da1d43c` on `fix/dot-zhq-doctor-quiet` (1 insertion). Not pushed.

## Evidence
Before, the first 5 lines of `task doctor` (from `/tmp/dot-zhq-before.txt`) were:

```
task: [doctor] echo "🔍 Dotfiles Health Check"
echo "========================"
echo ""

# Track failures
```

After (`/tmp/dot-zhq-after.txt`), the first lines are:

```
🔍 Dotfiles Health Check
========================

📋 Platform Check
  ✅ Omarchy detected
```

- Output after the change contains no `echo "` lines (0 matches). Total 59 lines, all results.
- Results block identical: the before file's results (from line 190 on) diff clean against the after file.
- Exit status: before 201, after 201. Live run has 2 pre-existing critical failures (`Missing or changed link` for herdr-app, ghostty, tmux files; not touched here).
- Forced failure: with every `PATH` directory containing `docket` removed, `task doctor` shows `❌ docket: NOT FOUND` and `⚠️ 3 critical check(s) failed`, and exits 201 (non-zero). Output still starts at the header.
- Before-state exit with the forced-failure PATH was not separately captured; the live before/after comparison above covers the unchanged exit.

## Gates
- `nice -n 19 task --concurrency 4 ci:run` → `✅ All CI checks passed` (exit 0) at HEAD `da1d43cce3bffed25abb69651f60bb7eed01d3e7`.
- `git status --short` clean after commit.
- Closeout recorded: `closeout.py gate dot-zhq --gate 'nice -n 19 task --concurrency 4 ci:run'` → `check_gate dot-zhq: ok`, `gates fix/dot-zhq-doctor-quiet: ok`.

## Review notes
- Standards: one-line change in the existing `silent: true` style. Pass.
- Spec: output starts at `🔍 Dotfiles Health Check`, no script text, exit status unchanged. Pass.
- Risk: no persistence, wire format, public API, shared config, or concurrency touched. `silent` only affects Task's echo of commands; stdout, stderr and exit codes of the script are unchanged. None.
- Critical/Important findings: none open.
- Unverified: none within scope. The 2 pre-existing failing link checks are outside this ticket.

## Remaining work
- None for dot-zhq.
- Discovered, not in scope: `task doctor` on this machine reports missing or changed links for `~/.config/herdr-app/*`, `ghostty/house.conf` and `tmux/dotfiles.conf`. Report for the coordinator to file if wanted.

## Try it
- Unit: `task doctor` in `~/dev/dotfiles-doctor-quiet` (branch `fix/dot-zhq-doctor-quiet`). Expect the first line `🔍 Dotfiles Health Check`.
- Browser preview: none (no user-facing UI, `Browser checks: None`).
