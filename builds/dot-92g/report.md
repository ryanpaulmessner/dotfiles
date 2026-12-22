# dot-92g build report

## Changed

- `Taskfile.dist.yml` runs dispatch’s Herdr contract check in `task doctor`. A nonzero result prints the diagnostic and adds one critical failure. Missing `hc` or a missing script prints one skip line without adding a failure.
- `taskfiles/pacman.yml` runs the same check once after a successful fresh Herdr install. The check result does not change the install result. Existing installs and failed package installs do not run it.
- `scripts/herdr-contract.sh` uses `$HOME/dev/utils/skills` by default and accepts a `SKILLS_DIR` environment override. `scripts/test_herdr_contract.py` covers the four seams via `task ci:herdr-contract:test`, included in `ci:run`.

## Evidence

- Red first: ran each `HerdrContractTest` case individually with `python3 -B scripts/test_herdr_contract.py HerdrContractTest.<case>`. Observed missing pass output, exit 0 on script failure, exit 1 when the script was missing, and a pass line when `hc` was missing, respectively. After each change the focused suite passed; the final run reported `Ran 4 tests` and `OK`.
- `python3 -B /tmp/dot-92g-task-probe.py` ran the real Taskfile commands in a temporary checkout with a fake HOME, PATH, package installer and contract script. Doctor stayed green for a pass and counted exactly one failure for a fail. `pacman:sync` called the check exactly once on fresh success and still succeeded when the check failed; it skipped the check and preserved the result for an existing install and a failed install.
- Main-checkout `docket check` returned `valid: true` and no errors. Commit hooks passed, including `✅ All CI checks passed` from `ci:run`.

## Review notes

- Standards: fixed the formatter’s requested quote removal inside `[[ … ]]`; no remaining findings.
- Spec: four seams covered and doctor’s summary verified. No scope changes or remaining findings.
- Risk: the stubbed Taskfile run proved the install still propagates package errors while a contract failure is diagnostic only. The known intermittent live `hc wait` failure is reported as-is; this build does not retry it. The live contract, live package installation and macOS execution were not tested. No child terminals were started.

## Final gate

Passing HEAD: `187d166e5e3198803b947cda18b9e9f9a62d3a92`. `git status --short` was empty after the recorded gate.

1. `nice -n 19 task --concurrency 4 ci:run` — exit 0, recorded in `builds/dot-92g/gates.json` via `closeout.py gate`. Recorder output:

   ```text
   check_gate dot-92g: ok
   gates feat/dot-92g-hc-contract-doctor: ok
   ```
