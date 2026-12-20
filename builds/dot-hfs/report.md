# dot-hfs — build report

## What changed

Commit `694c2b9f9272e06159073925aeb6cb3c751bb19b` on `fix/dot-hfs-typed-verdicts`; worktree clean. `agents/claude-hooks/merge-approval.py` now accepts docket's `type_personal` and `type_prototyping` verdicts through the same checks as `records_only`. Docket still decides eligibility. The guard still requires the exact pull, `approved: true`, and a matching head pin; a non-null `approved_at` or any extra field is refused. The shared lookup retains the existing `records_only` compatibility for an omitted `approved_at`; docket's current format supplies explicit null. `AGENTS.md` and `agents/dev-root/AGENTS.md` document both reasons.

## Evidence

- Red: ran the three new `test_merge_approval.MergeApproval.test_*typed*` tests and four existing verdict tests via `python3 -B -m unittest -v` from `agents/claude-hooks`. Both valid typed cases were refused with `No approval on record`. The timestamp and wrong-pin cases still refused but failed the expected diagnostic for both reasons. Existing verdict tests passed before the change (`Ran 7 tests`, six failing typed subtests).
- Green: same command and tests, `Ran 7 tests ... OK`. Tests cover both pinned positive cases, false approval, non-null timestamp, extra `approved_head`/`blockers`, an unknown `type_production`, and a moved pin. The existing `owner_approved`, `records_only`, `approval_carried`, and `blocked` tests stayed green.
- The read-only legacy `verify-merge-approval/check.py --hook <worktree>/agents/claude-hooks/merge-approval.py` reported `check: no rule breaks (up to 2 world changes per run)`. Its model predates the typed verdicts; the shell-hook fixtures above verify those. Its separate source-text mutation harness was not run; its reason predicates are still anchored to older source.
- `docket check` in the main checkout returned `valid: true`. Commit hooks passed and printed `✅ All CI checks passed`. No real merge or live hook installation was attempted.

## Review

- **Standards — Ready.** No findings. One literal reason tuple drives both checks; no new parser or policy logic. The fixtures use the existing shell-hook boundary with a stub docket.
- **Spec — Ready.** No findings. The diff against `02e42c2c68efe74fd2c37c08605f5713ea379af1` changes only the reason handling, its tests, and the two required doc locations. Tracked-checkout, pin, command and flag handling are untouched. No visual change.
- **Risk — Ready for dotfiles; skills follow-up below.** The safety fact is that a new reason alone cannot authorize a merge: the typed fixtures exercised the real hook and rejected false approval, unexpected fields/types of verdict, a timestamp, and the wrong pin (proof level 4). Eligibility decisions and the installed docket version were not retested; they are outside this change. Before merging this guard change, follow docket's live decision for its own PR; this build supplies no merge authorization.

## Remaining work outside dotfiles

- Skills' Pi `pi/house-guard/index.ts:11` and agy `pi/house-guard/agy-hook.py:22` both call the shared `block-dangerous-shell.sh`; neither has its own verdict allowlist. No adapter implementation change is needed.
- Skills' separate `skills/dispatch/scripts/closeout.py:1157` still allows only `owner_approved` and `records_only` in `approved`, so it cannot produce a merge command from either new typed verdict. Route that and the legacy verifier update to skills. Neither repository nor live settings were changed here.

## Final gates

Recorded together from `~/dev/dotfiles` with:

```sh
python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate dot-hfs \
  --gate 'nice -n 19 task --concurrency 4 ci:hooks' \
  --gate 'nice -n 19 task --concurrency 4 ci:run'
```

The commands ran in the build worktree in that order. `builds/dot-hfs/gates.json` records exit `0` for both on `694c2b9f9272e06159073925aeb6cb3c751bb19b`. `closeout.py` captures successful gate output; its terminal printed `check_gate dot-hfs: ok` and `gates fix/dot-hfs-typed-verdicts: ok`, and exited `0`. The earlier direct `ci:hooks` attempt hit the shell tool's 180-second timeout; the recorded rerun completed. `git status --short` was empty after the final gates.

Herdr: `t47q` (plain gate command, exited); no child agent sessions.
