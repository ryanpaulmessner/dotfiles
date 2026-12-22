## Summary

```text
hc kill <address>
  unlabelled terminal or issue chat → leave existing policy alone
  ticket-labelled build             → resolve the build folder with docket from the target's cwd
    report newer than latest brief  → allow
    deliberate stop for this round  → allow
    neither                         → refuse and explain how to proceed
```

A deliberate stop is a `loop_record.py event <ticket> recovery` with a nonblank reason and `--evidence 'hc kill <terminal-address>'`. Reusing the existing event records intent without adding a new event type. The guard matches the canonical Herdr address and compares the event's timestamp, not `loop.md`'s mtime, with the latest brief. `AGENTS.md` names the refusal. `hc rm` and `closeout.py retire` are unchanged.

## Evidence

- **Before:** `test_roles.ShellRoles.test_kill_refuses_build_without_report` exercised the shell hook and failed with `0 != 2`: the coordinator's kill was allowed. The deliberate-stop test then went red with `2 != 0` before event support.
- **After:** All seven focused shell-hook cases passed. They cover missing, stale and equal-time reports, a current report, an unlabelled target, a deliberate stop, issue-chat and cleanup exclusions, and unreadable build records. A separate disposable-fixture probe fed the real `loop_record.py event` output to the hook and observed refusal before the event and allowance afterward. `docket check` returned `valid: true`.
- **Final gates:** `task --concurrency 4 ci:run` then `task --concurrency 4 ci:hooks`, both exit 0 at `69599f491ab777d30d0ae7bd23fcd036a94c6998` (`gates.json`). Herdr terminal `t6d2` exited 0 and printed `check_gate dot-t1g: ok` and `gates fix/dot-t1g-kill-guard: ok`. The `ci:hooks` process had node on PATH and the skills test file was present, so neither missing-prerequisite skip applied. The commit gate also ran pi's house-guard suite and printed `all ok`.
- No preview or live kill. The regression tests submit inert command text to the real hook with disposable build folders and stubbed Herdr responses.

## Merge Danger

**Door:** two-way. Reverting the hook change restores the previous policy.

**Blast Radius:** narrow. Literal `hc kill` through the existing hook in Herdr. If the guard cannot read the terminal or resolve its build records, it refuses rather than risking an early stop.

## Review notes

- **Standards:** Ready. Reuses the existing shell walk, bounded probes and role restrictions; no new registered hook. No Critical or Important findings.
- **Spec:** Ready. All four requested cases and the two cleanup exclusions are covered. A newer brief invalidates an earlier report or stop event. Issue chat and owner-chat policies are not broadened.
- **Risk:** Ready. The shell tests and writer-to-hook probe show a stale or unrelated event cannot substitute for a current stop record. `loop_record.py` timestamps have whole-second precision, so an event logged within the brief's same second cannot establish it is newer; record it again after that second. This is an accidental-stop guard, not atomic with Herdr's eventual kill. No live terminals were killed; `t6d2` is the only child and has exited.
