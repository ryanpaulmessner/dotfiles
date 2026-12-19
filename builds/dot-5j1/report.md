# dot-5j1 report: refuse pkill -f and killall in the shell guard

## What changed

Commit `644d89e` on `feat/dot-5j1-refuse-pattern-kill` (based on `2d57e66`):

- `agents/claude-hooks/block-dangerous-shell.sh`
  - New `pattern_kill` refusal: "pkill -f, pkill --full and killall match processes by name or command line; stop a process by its recorded PID with kill <pid>."
  - In `check()`, after the program name is resolved, refuse `killall` (any form) and `pkill` when any argument is `--full` or a short flag cluster containing `f` (`-f`, `-fx`, `-9 -f`, `-fe`).
  - The candidate filter now also selects `pkill` and `killall` (`\b(rm|pkill|killall)\b`), so the walk runs for them. The walk is the existing one: `bash -c`, `eval`, `find -exec`, `xargs`, `sudo` and other wrappers are covered by the same path.
- `agents/claude-hooks/test_dangerous_shell.py`: new `PatternKill` class with two tests (refused set with exact message; allowed set).
- `AGENTS.md` ("Claude shell hook"): one sentence naming the refusal and that plain `pkill <name>` stays allowed.

Not touched: the top-of-file exit-status block (dot-3mx), `docket-owner.py`, `merge-approval.py`, live `~/.claude/settings.json`, symlinks, skills repo.

## Evidence

- Seam 1 (tests first): before the hook change, `python3 -m unittest test_dangerous_shell.PatternKill` failed with 12 refusal subtests returning 0 (`pkill -f closeout`, `pkill --full x`, `pkill -fx y`, `killall node`, `true && pkill -f x`, `bash -c 'pkill -f x'`, plus wrapper cases). Allowed cases passed before and after.
- After the change: `PatternKill` 2/2 OK; full `test_dangerous_shell` 31/31 OK.
- Refusal text checked exactly: `BLOCKED: pkill -f, pkill --full and killall match processes by name or command line; stop a process by its recorded PID with kill <pid>.` plus `Command:` line.
- Allowed, checked: `kill 12345`, `pkill node`, `pkill -x node`, `pgrep -f x`, `echo 'pkill -f x'`, `echo killall node`, `hc kill t1`.
- Commit hook (lefthook pre-commit + commit-msg incl. `task ci:run`) passed on the commit.

## Review notes

Axes run in this session (no subagents), diff against `2d57e66`.

- Standards: Pass. Refusal follows the existing `sys.exit(<message>)` pattern and the `block-*` message style; tests follow the file's `invoke`/`run` style. The new `check()` line is ~120 columns, in line with neighbours in the same file. No Critical or Important findings.
- Spec: Pass. Seam 1 list (refused, allowed, message naming `kill <pid>`) matches the brief. Decision honoured: plain `pkill <name>` allowed; no new parser or regex over raw text (the new filter only widens the existing candidate `re.search`).
- Risk: Pass with residuals (below). No persistence, wire format, public API or shared config changed. Concurrency: none. Parse failure still fails closed (existing `except` path, unchanged). The `-[A-Za-z]*f[A-Za-z]*` match can over-refuse an argument that is a flag-looking token containing `f`; that is the intended fail-closed direction.

Open (residual, not fixed; out of the brief's stated scope):
1. `kill $(pgrep -f x)` is allowed. `pgrep -f` is explicitly allowed by the brief, so the pattern-to-PID pipeline is not closed. Owner decision whether `pgrep -f` should also be refused.
2. `pkill -F pidfile` is allowed (uppercase `-F` is not the pattern flag). Reads a PID file, not a pattern; left allowed.
3. Plain `pkill <name>` (no `-f`) is allowed by decision. The ticket names it as an open choice for owner review; `pkill -x node` is likewise allowed.
4. Other pattern-matching tools (`fuser -k`, `pidof | xargs kill`, `python -c os.kill`) are not in this change.

## Gates

Final HEAD: `644d89e1b8583a04d318d8ba0221074d5f4cc49d`.

1. `nice -n 19 task --concurrency 4 ci:hooks` → exit 0; `Ran 220 tests ... OK`. The log echoes the house-guard script's `skip` text; the house-guard test itself ran (`all ok`, exit 0, run directly with the same env).
2. `nice -n 19 task --concurrency 4 ci:run` → exit 0; `✅ All CI checks passed`.

Recorded with closeout: `closeout.py gate dot-5j1 --gate 'nice -n 19 task --concurrency 4 ci:hooks' --gate 'nice -n 19 task --concurrency 4 ci:run'` → `check_gate dot-5j1: ok`, `gates feat/dot-5j1-refuse-pattern-kill: ok`.

Stray files: my direct unittest runs created `agents/claude-hooks/__pycache__/`; removed. `git status --short` shows only `?? .pi/`, which was already present before this build started (not created or touched by me). Left in place; the coordinator should decide whether it is ignored or removed.

## Try it

Not user-facing (guard behaviour only; nothing a user sees changes). No preview, walkthrough or recording.

## Remaining work

- None in scope. Owner decisions listed in Review notes (1, 3).
- Discovered, not created as tickets here: `pgrep -f` as a pattern-to-PID bypass (residual 1).

## Terminals

No child sessions or terminals were started by this build. No `hc kill` needed.
