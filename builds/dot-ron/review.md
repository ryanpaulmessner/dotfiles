# Review: dot-ron

Author and reviewer: coordinator (self-build, no independent review).

## Standards

- One helper, `stand_in()`, replaces 15 places that wrote and marked a script executable.
- A test fails if a hook test makes a new executable another way.
- No open findings.

## Spec

- **Cause:** macOS checks each new executable on its first run. Over 60 runs of each, a new file took 180 ms (median) and
  385 ms at most. A file that had run before took 8 ms. The tests wrote new stand-ins for almost every case.
- **Fix:** each stand-in is a link to one shared script that has already run. Its commands are in a text file beside it.
- No time limit, assertion, guard file or `task ci:hooks` changed. There are no retries.
- **Added to the ticket:** `test_installed_go_state` runs the installed `go-state.py`, which now calls
  `docket instruction list`. The stand-in refused it, so every gate in this repo failed. The stand-in now answers it.

## Risk

- Only tests and one paragraph in `AGENTS.md` change.
- The shared script is read-only, so a test that writes over its stand-in fails instead of changing the others.
- A test can still fail if the machine is too busy to start any program within the guards' limits.
- Not run on Omarchy.
