# dot-i65 — carried merge approvals

## Changed

- `agents/claude-hooks/merge-approval.py` accepts `approval_carried` only with `approved: true`, a full lowercase 40-hex `approved_head`, and the current `head` matching the existing pin. Any other verdict with `approved_head` is refused. Docket, not the hook, determines whether the intervening commits are clean base-branch merges.
- Added shell-hook CLI regressions in `agents/claude-hooks/test_merge_approval.py` and documented the exception in `AGENTS.md` and `agents/dev-root/AGENTS.md`. No changes to the flag loop, shell-string checks, installed hooks, or live settings.

## Evidence

- Red: `PYTHONDONTWRITEBYTECODE=1 python3.14 -m unittest discover -s agents/claude-hooks -p test_merge_approval.py -k approval_carried -v`. Before the change, a valid carried verdict was refused (`Unexpected approval response`, exit 2 instead of 0); missing original head, false approval and current-head mismatch were already refused but failed the new diagnostic assertions. Malformed original heads, extra fields on other reasons and the unknown reason were already refused and stayed refused. `test_merge_authority` and `test_records_only_verdict` passed before the change.
- Green: `PYTHONDONTWRITEBYTECODE=1 python3.14 -m unittest discover -s agents/claude-hooks -p test_merge_approval.py -v` → 35 tests, `OK`, including both unchanged-reason tests. An in-memory comparison of base and current `require_approval` returned identical outcomes and diagnostics for 1,152 legacy verdict combinations.
- Docket's producer contract matches `crates/docket-cli/src/pull.rs:243–276` and its receipt test at `crates/docket-cli/tests/receipt.rs:1322–1353`. The installed `docket pull show --help` still describes only `owner_approved`; no live PR was used to verify the binary's carried output.

## Review

- **Standards:** Ready; no findings. Required fields remain explicit and the checks follow the existing fail-closed pattern. No new state or abstractions.
- **Spec:** Ready; no findings. CLI tests exercise the allowed carried verdict, false approval, mismatched head, missing or malformed original head, and reason exclusivity. Existing owner-approved and records-only verdicts still pass. The diff against `c2d4a0a4123157e900cd0e3e22adf50d9ed531db` never touches the flag loop or sibling work.
- **Risk:** Ready within scope; the CLI test accepts a current-head pin different from the original approved head and refuses a changed current head. This is proof level 4, through the real shell hook with a stub docket. Pi house-guard and agy share `block-dangerous-shell.sh`. The separate Skills closeout verifier still rejects carried verdicts and its formal-verifier fixtures/mutants target the legacy shape; this was sent to the coordinator as follow-up. Live GitHub merge, Docket's clean-merge calculation, and Skills changes were not exercised here.

## Final gates

Commit and passing HEAD: `09b02557035b307d9455ec2cb8985f01498e3918` (`fix: accept docket carried merge approvals`). `git status --short` was empty after gates.

Recorded in `builds/dot-i65/gates.json` by `closeout.py gate dot-i65` from the main checkout, in order:

1. `nice -n 19 task --concurrency 4 ci:hooks` — exit 0; direct run reported house-guard `all ok` and `Ran 242 tests ... OK`.
2. `nice -n 19 task --concurrency 4 ci:run` — exit 0; commit-msg CI also printed `All CI checks passed`.

Closeout output: `check_gate dot-i65: ok` and `gates fix/dot-i65-approval-carried: ok`. Receipt base resolved by closeout: `f0bdedb2c01246e7c573ee5f3427da62b812f5cc` (review used the brief's base above).

Both gate terminals exited normally (`t317`, `t31f`). No interactive test agents, preview, or browser checks. No remaining changes in this build; publication and any sibling integration belong to the coordinator.
