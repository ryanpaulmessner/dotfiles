# Review: dot-1d0

Head e38e0a6. Gates passed (gates.json). The key set covers all ten v1 `guard_paths_keys`. `read_inventory` keeps its old key logic, and the Linux installer route and the order of declaring before installing are correct.

## Important

- **A machine without docket fails install and sync.** `docket:declare-guard` runs on both platforms with no condition. When `docket contract` is unavailable and `$DOCKET_DIR` has no checkout, `read_contract` raises, the task exits 1, and `task install` / `task sync` stop before `claude:hooks` and everything after. `docket:install` skips that same case ("Skipping docket install: checkout not found"). Before this change, a docket-less machine installed cleanly, so that is a regression. Fix: when `docket` is not on PATH and the checkout is absent, print one skip line and exit 0. Keep the failure when a contract is readable but has unknown keys or the wrong version. Apply the same rule in `task doctor`: with no docket on PATH, print a skip line instead of counting a failure. Add tests for both skips with a temporary HOME and PATH.

## Noted, no change

- Until skills writes `launcher.json`, `task docket:install` exits nonzero on Omarchy. That stops `task install` and `task sync` at that step, as docket's rollout intends. The PR states it under Merge Danger.
- The macOS installer route was not exercised on Linux.
