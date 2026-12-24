## Summary

```text
Declare: no docket on PATH and no checkout → skip without writing
Doctor:  no docket on PATH                 → skip the declaration check
All other cases                            → keep the original validation
```

## Evidence

- **Before:** Both new skip tests failed on `returncode`: the declaration command exited 1 with `Cannot read docket contract --json or the checkout contract`; doctor's declaration command exited 1 with `Missing or mismatched`.
- **After:** With a temporary HOME, no Docket on PATH, and no checkout, `task docket:declare-guard` exited 0, printed `Skipping Docket guard hook declaration: docket is not on PATH and the checkout is missing`, and left no declaration. The doctor test verified `Skipping Docket guard hook declaration check: docket is not on PATH` and exit 0 even with a checkout present. The live `--check-contract` still reported `✅ Docket guard hook declares consumer contract v1`.
- `python3 -B -m unittest discover -s agents/claude-hooks -p test_docket_contract.py -v`: 11 passed, including `projects_extra`, unsupported version, a checkout missing its contract file, an older Docket with no checkout, and doctor with an installed Docket but a missing or mismatched declaration.
- Final HEAD `0b37f3a483953fb949dedc666078f9216d56fb6d`, clean worktree. Both gates exited 0, in order. Node and the skills test file were present; the commit-time Node suite also printed `all ok`.

```sh
(cd ~/dev/dotfiles && GOMAXPROCS=4 nice -n 19 python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate dot-1d0 --gate 'task --concurrency 4 ci:run' --gate 'task --concurrency 4 ci:hooks')
```

```text
check_gate dot-1d0: ok
gates chore/dot-1d0-docket-contract: ok
```

`builds/dot-1d0/gates.json` records local tracking base `01165a3d00cce99c532522b04221b344dd04a497`; the branch was reviewed against brief base `d80263d65afeca270637a3cac3272db9691cf92e`. Gate terminal `t6gy` exited; no test agents or browser preview.

## Merge Danger

**Door:** two-way.

**Blast Radius:** installation. Skipping the declaration does not create or refresh it. Existing validations still fail when a contract source is expected but unreadable or unsupported.

## Review notes

- **Standards:** No open findings. Checkout path resolution is shared; the skip branches do not touch the guard's shell or file-write policy.
- **Spec:** Fixed the Important fresh-machine install/sync regression. Doctor skips only the new declaration check, not the existing `docket` executable check under Git Hooks. Did not run whole install/sync or rerun the installer, per brief. The original [installer and doctor output](report.md) stands: the successful install waits on skills' launcher declaration, and overall doctor still has two unrelated symlink failures in the worktree. macOS installer execution remains unverified.
- **Risk:** No open findings. The real Task probe verified the no-write skip, and the fixture tests kept each validation failure distinct from the no-Docket skip.
