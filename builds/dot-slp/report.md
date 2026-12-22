# dot-slp report: capacity commands in the guard's built-in owner list

## Summary

- `MINIMUM['owner_commands']` in `agents/claude-hooks/docket-owner.py` now includes `capacity order` and `capacity set`, matching docket's live `guard paths` answer.
- New test `test_capacity_commands_are_built_in` in `agents/claude-hooks/test_docket_owner.py` checks the built-in list for a live answer that omits both commands and for the fallback.
- Commits on `fix/dot-slp-capacity-owner-commands`: `711ba84` (fix and test), `fd60710` (test stops writing bytecode). Nothing pushed.
- Coordinator decision (option A): the brief's pipe-refusal expectation could not be met through `owner_commands`, so the seam-1 test checks the list, not a pipe refusal.

## Evidence

- Seam 1 red before the change: with the answer omitting both commands, the list lacked them. Test output: `'capacity set' not found in ['build-limit', 'future act', 'work-branch']` (live) and `... ['build-limit', 'work-branch']` (fallback).
- Seam 1 green after the change, and the full `test_docket_owner` module passes (48 tests).
- Seam 2 holds: `docket capacity --json | python3 -c "print(1)"` is allowed on the live answer (exit 0, checked against the real hook).
- Live multi-word form: `docket guard paths --json` lists `"capacity order"` and `"capacity set"` as space-joined strings. `read_pipe()` joins args with spaces and matches `command == verb or command.startswith(verb + ' ')`, so the list entries match the same form.
- Gates, at HEAD `fd60710`:
  - `nice -n 19 task --concurrency 4 ci:hooks` → exit 0, `Ran 219 tests ... OK` (the house-guard suite ran as part of it).
  - `nice -n 19 task --concurrency 4 ci:run` → exit 0, `✅ All CI checks passed`.
  - `git status --short` clean for tracked files; only the pre-existing untracked `.pi/` remains (it was present before this build started and is not mine).
- Closeout recorded: `closeout.py gate dot-slp` → `check_gate dot-slp: ok`, `gates fix/dot-slp-capacity-owner-commands: ok`.

## Findings that change the brief's premise

- `owner_commands` only changes `read_pipe()`'s answer, and only for commands that also match `READ_PIPES`. `capacity`, `capacity set` and `capacity order` never match `READ_PIPES`, so `read_pipe()` returns the same value before and after the change for every capacity input (probed both versions).
- The live hook allows bare `docket capacity set 3 | python3 -c "print(1)"` (exit 0). `docket build-limit 3 | ...` and `docket go demo-1 | ...` are allowed too. Only `--owner` is refused (`owner_flags`). So the brief's expected pipe refusal does not occur for these commands either before or after this change.
- On fallback, every docket pipe into a script is refused, including `docket ready`. That is existing behavior and not part of this ticket.

## Review notes

Diff reviewed against 2d57e66 (Standards, Spec, Risk, run in this session with no subagents).

- Standards: the MINIMUM line and the test probe line are longer than the surrounding lines (about 125 columns). Minor; left as is because `ci:run` passes and this is cosmetic. Open.
- Spec: MINIMUM matches the decided set. Seam 1 is a list check, not a pipe refusal (coordinator decision). Seam 2 holds. Fixed nothing further.
- Risk: no persistence, wire format, public API or concurrency change. The only effect is list membership, which changes no outcome for pipes today.
- Critical and Important findings: none.
- Unverified: behavior of older docket answers beyond the fallback path. The list is unioned with the live answer, so entries missing from an older answer are topped up.

## Remaining work

- None for dot-slp. Follow-up for the coordinator to decide: bare owner commands piped into a script are not refused by `owner_commands`. A rule for that would be a guard change beyond this ticket (it would also cover `build-limit` and `go`).
- Sibling overlap: dot-dce also edits `docket-owner.py`. Coordinator said it will merge at publish; my change stays in MINIMUM and my test.

## Commits

- `711ba84` fix(dot-slp): add capacity set and capacity order to the guard's built-in owner commands
- `fd60710` test(dot-slp): keep the capacity probe from writing bytecode

## Try it

Not user-facing: no preview unit, walkthrough or recording.
