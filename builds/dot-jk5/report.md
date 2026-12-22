# dot-jk5 report

Branch: `fix/dot-jk5-owner-commands` at `5d188451faaa6206385dabe8a4043b4da8677dcd` (base `90c83c8`).

## Summary

Partial by design, per your answer A. The brief's premise did not hold, so the guard code is unchanged.

- Fallback already refuses all 12 commands. On `guard paths` failure, every `docket` command at command head raises `QueryFailure` (`docket-owner.py` lines 395-397, exit 5), so refusal does not depend on `MINIMUM`.
- `MINIMUM['owner_commands']` is read only by `read_pipe()`. `read_pipe()` returns False whenever `inventory() is None` (line 506). So adding the 12 to `MINIMUM` would change nothing on fallback. I left `MINIMUM` as is.
- The brief's seam 2 expected plain `docket check` to stay allowed on fallback. Today it is refused (exit 5, "task docket:install"). The existing `test_failed_paths_query` asserts the same for `docket ready`. Not changed, per your decision (B not filed).

## Changes

- `agents/claude-hooks/test_docket_owner.py`: new `test_fallback_refuses_newer_owner_commands`. It runs 27 forms of the 12 commands (with and without the owner flag, plus `docket check --clean-closed` and `docket triage demo-1 park`) on fallback and asserts refusal with `task docket:install`.
- Commit: `5d18845 test(hooks): pin docket's newer owner commands refused on fallback (dot-jk5)`.

Red-first: the new test passes on the unchanged guard. That is expected for a pinning test, and I did not force a red. The probe I ran first confirmed the same.

## Evidence

- Probe (before the test was written): on a fake docket exiting 2 for `guard paths`, all 27 forms (including `docket check` and `docket check | python3 -c ...`) exit 5. On the live answer, the same forms split as docket's own answer does: owner-flag forms exit 1, `docket check`, `docket triage --list` and similar read forms exit 0.
- `docket guard paths --json` (live) lists the 12 in `owner_commands`. `docket <cmd> --help` confirms the owner-only forms carry `--owner`. `remote act` is not a docket command on this machine (`unknown command 'remote'`).
- New test: `python3 -m unittest -k fallback_refuses_newer` → OK.

## Review notes

Code-review (Standards, Spec, Risk) on the one-file, test-only diff:

- Standards: the test follows the existing `self.check` pattern. Comment cites dot-jk5. No open findings.
- Spec: the test pins the 12 refusals on fallback. Seam 2 (plain `docket check` allowed on fallback) is not implemented and is recorded as not met above; you chose not to change the guard.
- Risk: no persistence, wire format, public API, shared config or concurrency change. The new test touches no real records.

Open: none in the diff. The docstring at line 71 was reviewed; it does not claim `MINIMUM` gates commands on fallback, so no change.

## Remaining work

- None on this branch. Ticket status and close are the coordinator's. If you want option B (fallback allows non-owner docket forms), that needs a separate ticket.

## Gates

Commit hook also ran `ci:run` (green) at commit time.

1. `nice -n 19 task --concurrency 4 ci:hooks` → exit 0, `Ran 239 tests ... OK`.
2. `nice -n 19 task --concurrency 4 ci:run` → exit 0, `✅ All CI checks passed`.

`git status --short` is clean at `5d18845`. I removed a stray `agents/claude-hooks/__pycache__/` from my own unittest run before the gates.

Closeout (run from the main checkout as the brief's command specifies):

```
cd "~/dev/dotfiles" && python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate dot-jk5 --gate 'nice -n 19 task --concurrency 4 ci:hooks' --gate 'nice -n 19 task --concurrency 4 ci:run'
```

Output: `check_gate dot-jk5: ok`, `gates fix/dot-jk5-owner-commands: ok`. Passing HEAD `5d188451faaa6206385dabe8a4043b4da8677dcd`.

## Try it

Not user-facing. No preview, browser check or walkthrough.
