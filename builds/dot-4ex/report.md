# dot-4ex build report

## Changed

- `agents/claude-hooks/stalled-go.py` excludes a stalled ticket if Docket lists it in `waiting` or gives it a grant that expires after the current UTC time. Expired grants and missing, invalid, or timezone-less expiry values do not account for a ticket.
- `agents/claude-hooks/test_stalled_go.py` replays Claude Stop events against those cases. `AGENTS.md` documents the grant exception. No live settings changed.

## Evidence

- Ran the five focused `test_stalled_go.StalledGo` cases with `python3 -B -m unittest -v` from `agents/claude-hooks`. Before the fix, `test_unexpired_grant_is_accounted` reported `demo-1`, and `test_only_unexpired_grants_are_accounted` reported `[1, 2, 3, 4, 5, 6]` instead of `[1, 2, 3, 4, 5]`. The waiting, unreadable-capacity and scope/conditional-query cases passed before and after. All five passed after the fix.
- Removing just `expires > now` made the mixed-grant replay fail with `[2, 3, 4, 5]`: the test caught the expired ticket being hidden. Restored the comparison.
- The focused Stop hook module run reported `Ran 35 tests` and `OK`. Five lookup queries found the amended `AGENTS.md` bullet. `docket check` in the main checkout returned `valid: true`.

## Review

Reviewed against `b2592cd4b7f5fdfec511d8d92255bcc7ba84d742`.

- **Standards:** No open findings. The change is a local filter, not a new lifecycle. The tests exercise the hook as a subprocess.
- **Spec:** No open findings. Missing `granted` preserves waiting-only behavior. Expired or unreadable expiry values leave tickets stalled; the capacity call still runs only when there are stalled tickets.
- **Risk:** No open findings. The load-bearing fact is that a bad expiry does not hide its own ticket or undo filtering of valid grants and waiting entries. The mixed-grant and unreadable-capacity CLI replays proved this at the subprocess seam (level 4). Live deployment was out of scope.

## Final gates

Passing HEAD: `5d95cea910efa31908582911be546d88525fa2b5`. `git status --short` was empty after the gates.

Recorded from the main checkout in `builds/dot-4ex/gates.json`, in this order:

1. `nice -n 19 task --concurrency 4 ci:hooks` — exit 0.
2. `nice -n 19 task --concurrency 4 ci:run` — exit 0.

`closeout.py gate` captures successful subprocess output. The wrapper exited 0 and printed:

```text
check_gate dot-4ex: ok
gates fix/dot-4ex-stalled-grants: ok
```

Two timed commit attempts cut off the slow commit-msg CI before it finished. The persistent retry completed with all hooks enabled and printed `All CI checks passed`.

Remaining build work: none. Finished Herdr terminals for coordinator retirement: `t48v` (focused module), `t491` (commit), `t498` (final gates). No child agent sessions were started.
