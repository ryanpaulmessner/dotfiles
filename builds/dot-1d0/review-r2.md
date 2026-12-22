# Review r2: dot-1d0

Head 0b37f3a.

## Verdict

Ready to publish.

## Findings from r1

- **Important (fixed):** with no `docket` on PATH and no checkout, `--declare-contract` now prints a skip line, exits 0 and writes nothing. `--check-contract` skips when `docket` is not on PATH. Unknown keys, an unsupported version and a missing or mismatched declaration with docket installed still fail. Tests cover each case.

## Checks run by the coordinator

- `python3 -B -m unittest discover -s agents/claude-hooks -p test_docket_contract.py`: 11 tests OK.
- `task dot:leaks`: no leaks found.
- Gates in `gates.json` at 0b37f3a: `task --concurrency 4 ci:run` and `task --concurrency 4 ci:hooks`, both exit 0.
- Worktree clean.

## Still open outside this ticket

- `task docket:install` refuses until skills writes `~/.config/docket/consumer-contract/launcher.json`. Until then, `task install` and `task sync` on Omarchy stop at that step. The PR says so.
- The macOS installer route is untested.
