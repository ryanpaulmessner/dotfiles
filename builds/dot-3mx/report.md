# dot-3mx report: git timeout message in the shell guard

## What changed

Commit `3a75c1d` on `fix/dot-3mx-git-timeout-message` (base `2d57e66`):

- `agents/claude-hooks/docket-owner.py`: `main()` returns **6** for `GitTimeout` (was 1). Still refused (exit 2 from the shell hook), nothing else changes.
- `agents/claude-hooks/block-dangerous-shell.sh`: exit-status block maps 6 to
  `git did not answer within 2 seconds, so the guard could not tell whether this command writes a docket record. Try again once git responds.`
  stderr is still discarded, as before.
- `agents/claude-hooks/test_git_limits.py`:
  - seam 1: `test_hung_git_refuses_shell_record_write` became `..._naming_git`. It asserts the git message and that the file-tool/unclear wording is absent.
  - seam 2: class methods for statuses 1, 3, 4, 5 that pin the exact current refusal text.
  - guard test that the hard-coded "2 seconds" in the shell equals `docket-owner.GIT_LIMIT`.

## Evidence

- Red first: before the fix, `test_hung_git_refuses_shell_record_write_naming_git` failed with
  `'BLOCKED: git did not answer within 2 seconds' not found in 'BLOCKED: Owner action or unclear target: ask the owner through a docket question.\nCommand: touch questions/a\n'`.
  Status 1, 3, 4 and 5 tests passed on the old code, so they pin current behaviour.
- After the fix, `test_git_limits` 12/12 OK (hung `touch questions/a` refused in about 2 s with the git message).
- Focused suites `test_git_limits test_dangerous_shell test_docket_owner test_block_file_write test_roles`: 117 tests OK.
- Status probes used: 1 = `docket go demo-1 --owner`; 3 = `python -c "open(dest, 'w').write('questions/q.md')"`; 4 = `touch .git/docket/approvals/a`; 5 = `docket note demo-1 hi` with `FAILURE=old` (stub `guard paths` fails).
- `block-file-write.py` loads `docket-owner.py` via `runpy` and calls only `file_write`, so status 6 does not reach it.
- Nothing allowed or refused changed: every verdict in `test_slow_git_keeps_verdicts` and the full suites is unchanged.

## Review notes

Diff reviewed against `2d57e666b0ea9bd5399415874a279e9d9b85d1a3`. Axes run in this session, no subagents.

- **Standards: no open findings.** The new exit comment is short. Shell line length matches its neighbours. One fix made during review: the shell message hard-codes "2 seconds", so I added a test tying it to `GIT_LIMIT`.
- **Spec: met.** Seam 1 red then green. Seam 2 covers statuses 1, 3, 4, 5 (exact text). Status 6 is the dedicated status. Stderr not passed through. Goal wording as specified.
- **Risk: no open findings.**
  - Persistence, wire formats, public APIs, shared config and concurrency: unchanged. Exit codes are internal to the hook pair; the only caller of status 1 is the shell hook, which now handles 6 separately.
  - `docket-owner.py` is also used by `block-file-write.py` through `runpy`, and that caller does not read `main()`'s status.
  - Concurrency: the git deadline and cache are untouched.
- **Open, not in scope:** `branch-ticket.py`'s push-path message says "git did not answer within 1 second" with its own limit. It's outside this brief's scope, and it already names git.

## Design flag for the coordinator

The brief's Design section says "nothing a user sees changes". This change changes the refusal text a user sees when git times out, which is the Goal. I treated the Goal as the authorised change. If Design means "no change beyond the Goal text", this is the one visible change. Please confirm.

## Remaining work

None for this brief. No product build or Try-it (hook text only). No browser checks, no preview server, no walkthrough.

## Test sessions

I started no child or scratch sessions. Nothing to kill.

## Gates

Run from the worktree root, at HEAD `3a75c1d9d502aa1ea7738c73b8938c3c378e5119`:

1. `nice -n 19 task --concurrency 4 ci:hooks` → exit 0, 223 tests OK (includes house-guard test).
2. `nice -n 19 task --concurrency 4 ci:run` → exit 0, `✅ All CI checks passed`.

Recorded with `closeout.py gate dot-3mx`: both `ok`, `gates fix/dot-3mx-git-timeout-message: ok`.

`git status --short` shows only `?? .pi/`. It was already there before my first command. The gates created no files.

No `docket` question, hold, release or go was run. No ticket status was changed. Nothing was pushed.
