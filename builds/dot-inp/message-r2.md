# dot-inp: one fix before publishing

Accepted as built except for one defect.

## Defect: the two Stop hooks now fail closed when Python is unavailable

`hook-python.sh` exits 2 when no Python 3.14 is found. For the PreToolUse guards that is right (fail closed).
For the two Stop entries (`recorded-asks.py`, `stalled-go.py`) Claude Code treats exit 2 as "block the stop and
feed stderr back to the model". Because the launcher fails before either script runs, their own
`stop_hook_active` protection never executes, so on a Mac without Python 3.14 every attempt to end a turn is
blocked again and again. Before this change a missing or old python3 made those hooks error without blocking.

## Wanted

- Stop entries must never block when the interpreter is missing or too old: they exit with a non-blocking
  status and print the same one-line message on stderr. PreToolUse entries keep exit 2.
- Do it in the one launcher (for example a flag the Stop entries pass), not by duplicating the version check.
- Tests: with a fake old python3, each Stop entry's registered command exits non-zero but not 2 and prints the
  one line; each PreToolUse entry still exits 2. With the real interpreter all five behave as today.
- If the registered command strings change again, keep the registrar's retirement of the three old
  `python3 -I` strings working and make sure it does not leave the round-1 strings behind in a settings file
  that never had them (they were never registered anywhere, so no migration is needed for them).

Same gates and report rules as the brief. Append a "Round 2" section to the report and send the report path again.
