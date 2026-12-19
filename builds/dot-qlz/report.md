# dot-qlz report: trash and trash-put count as removals

Branch `fix/dot-qlz-trash-remover`, commit `c7842b1`, HEAD unchanged since the gates.

## What changed

- `agents/claude-hooks/docket-owner.py`: `trash` and `trash-put` added to `WRITERS` and to `REMOVERS`. Nothing else changed in the hook.
- `agents/claude-hooks/test_docket_owner.py`: new `test_trash_record_folders` covering seams 1 and 2 inside the existing `folder_moves` sandbox.

## Evidence

- Red first: before the change, all four seam-1 refusals passed through with exit 0 (`trash <data root>`, `trash <data root>/records/x`, `trash-put <repo>/.git/docket`, `trash -- <data root>`).
- After the change: `test_trash_record_folders` passes. Seam 2 (`trash /tmp/x`, `trash-put /tmp/x`) exits 0.
- Full hook suite: `python3 -m unittest test_docket_owner`: 53 tests OK.
- Gates, run from the worktree root with `nice -n 19 task --concurrency 4`:
  1. `ci:hooks`: 232 tests OK (includes the house-guard test).
  2. `ci:run`: `✅ All CI checks passed`.
- The commit's own pre-commit and commit-msg hooks also ran `ci:run` and passed.
- `git status --short` is clean apart from `.pi/`, which was already there before I started.
- Closeout: `closeout.py gate dot-qlz` recorded both gates for `fix/dot-qlz-trash-remover`: `gates fix/dot-qlz-trash-remover: ok`.
  Gate commands, in order:
  - `nice -n 19 task --concurrency 4 ci:hooks`
  - `nice -n 19 task --concurrency 4 ci:run`

## Code review

- **Standards:** the new names follow the existing set literals and the `REMOVERS` style. The test follows the `folder_moves` pattern. Pass.
- **Spec:** seams 1 and 2 are covered and seam 1 failed before the change. Pass.
- **Risk (persistence, wire formats, public APIs, shared config, concurrency):** the change touches the owner guard only. It does not touch config, the wire format or the data on disk. Concurrency is not involved.
  - Finding (Important, open, not fixed): `removals()` scans every word, not only the command position, so a bare word `trash` now marks the words after it as removal targets. Probed with the hook:
    - `grep -r trash .` → refused (exit 2). This is new.
    - `echo trash .` → refused (exit 2).
    - `echo rm .` → refused (exit 2) at the base commit too. So this is an existing quirk for `rm`, and `trash` now shares it.
    - `trash /tmp/x` and `trash-put /tmp/x` → allowed.
  - Fixing it means changing how `removals()` picks command positions, which goes beyond the brief's "no other change" decision. I have not fixed it. Asked the coordinator to decide.
- Fixed findings: none needed. No Critical findings.

## Other trash front ends on this machine

- `trash` (mise shim): present. Its real command-name form is `trash`; `trash-put` is not on PATH, so the hook covers it by name only.
- `gio trash` (`/usr/sbin/gio`): present. Not covered. `gio` is not in `WRITERS` or `REMOVERS`.
- `kioclient`, `kioclient5`, `kioclient6`, `gtrash`, `trash-cli`: absent on this machine.
- Not added, per brief.

## Remaining work

- Decision on the bare-word `trash` false positive (above).
- Possible follow-up: cover `gio trash` if you want it guarded (not added here).

## Try it

Not user-facing. The change is in a shell-guard hook only, so there is no preview unit, owner or URL to report.

## Discovered work

None created. No tickets were changed.
