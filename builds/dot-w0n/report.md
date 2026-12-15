# dot-w0n — ready for coordinator review

Commit `a83ab029dc77c5dac2dcc041c88eaa0dc7b0d1dd` on `fix/dot-w0n-stop-hook-go-state-import`. No push or deployment. Ticket in progress for coordinator close-out. No test terminals started.

`agents/claude-hooks/stalled-go.py` now launches the script with `-E -s -B`. File execution puts the trusted script directory first, not the caller’s working directory. This avoids a custom import bootstrap, still ignores Python environment settings and user site, and prevents bytecode writes to the skills checkout. Timeout, failure handling and registered commands are unchanged.

## Evidence

- Main checkout, `python3 -I ~/.claude/skills/dispatch/scripts/go-state.py`: `ModuleNotFoundError: No module named 'house_toml'`.
- Before the hook change, `test_installed_go_state` and `test_stale_hold` both failed with `go-state.py check unavailable.` Afterward all 25 stalled-go tests passed, including the installed script and sibling-import stand-in. With an empty HOME the installed test skipped explicitly: `dispatch skills checkout not installed (go-state.py missing)`.
- Actual scratch coordinator Stop stdout (exit 0, empty stderr), real installed script symlinked into scratch HOME, fixture docket and Herdr:

```json
{"decision": "block", "reason": "Stale holds:\ndemo-1 (14177937 minutes): waiting for logs\nDo it yourself, check the fact directly, or file an owner step and re-hold with --waits-on owner."}
```

## Review against a143bf391c0d9fc8fb9cc8eeca1d0fd8ad94f9d6

- Standards: no findings. Only the hook and its existing scratch test fixture changed. Scratch Git uses an explicit environment.
- Spec: no findings. Both regressions went red then green; unavailable checks still warn without blocking on their own.
- Risk: no findings requiring changes. Both coordinator paths trust the skills folder for sibling imports. No new persistence, protocol, shared configuration or concurrency changes.
- Not verified: live coordinator, real docket/Herdr data, macOS, or unread reports with the installed script (stand-in coverage only). Spawn cost excluded by brief. No open fixes.

## Final gates

- `nice -n 19 python3 -B -m unittest discover -s agents/claude-hooks`: `Ran 125 tests in 58.291s` / `OK`, installed test ran, no skips.
- `task ci:run` via commit-msg under nice: `✅ All CI checks passed` (26.00s). This task does not invoke test_stalled_go.py, so the installed test was not selected, not skipped. Consider adding the module to CI separately; taskfiles are outside scope.
- `docket check`: `{"valid":true,"errors":[]}`. Pre-commit formatting and leak checks passed. Pre-existing untracked `.pi/` left alone.
