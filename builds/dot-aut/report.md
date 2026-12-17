# dot-aut — ready for coordinator review

Commit `931a5fa674c855e024c4ab95d38ab7e2792fa5b5` on `fix/dot-aut-stop-hook-repeats-for-routed-repos`. No push, installation or live config changes. No child terminals.

Global Stop checks now remember the last complete set across routed repos. Each terminal gets one 32-byte digest in `$XDG_STATE_HOME/claude-hooks/stalled-go/<sha256(HC_TERMINAL_ID)>` (default `~/.local/state/claude-hooks/stalled-go/`). The set includes absolute repo paths, stalled IDs, hold IDs and reasons, report IDs and paths. Age and ordering don't count. Empty clears it; incomplete checks leave it alone. Repo coordinators keep blocking every turn.

## Evidence

`test_global_blocks_once_per_stalled_set` failed before the fix: the second Stop returned another block. It now passes, including a newly added ticket. Subprocess replay with fake hc, docket and go-state, scratch HOME/state, unchanged demo ticket, exit 0 and empty stderr each time. Actual stdout:

```text
Global 1:
{"decision": "block", "reason": "Notify the owner once; leave these actions to the repo coordinator.\n\nStalled Go tickets:\ndemo: demo-1: Task 1\nFor each ticket: launch a build, record a hold with a reason, or file the question or owner step it awaits."}
Global 2: (empty)
Repo 1:
{"decision": "block", "reason": "Stalled Go tickets:\ndemo-1: Task 1\nFor each ticket: launch a build, record a hold with a reason, or file the question or owner step it awaits."}
Repo 2:
{"decision": "block", "reason": "Stalled Go tickets:\ndemo-1: Task 1\nFor each ticket: launch a build, record a hold with a reason, or file the question or owner step it awaits."}
```

## Review against d5a98a4edd912e8559f3305577a5d94f753f5f02

- Standards: only the three requested files; isolated subprocess fixtures, no machine-specific paths or registration changes. No open findings.
- Spec: repeated and changed sets, age-only changes, empty/reset, same-named repos, distinct terminals, repo repeats, partial probes and state recovery covered. No open findings.
- Risk: fixed a reproduced sort failure on mixed null/string stalled IDs by rejecting invalid IDs before fingerprinting (`test_global_malformed_stalled_ids_preserve_notice`). Atomic replacement prevents torn writes. Concurrent Stops in the same terminal could both notify before replacement; no cross-process serialization. Unavailable storage favors repeat notices. No open Critical or Important findings.

## Final gates

- `nice -n 19 python3 -B -m unittest discover -s agents/claude-hooks`: Ran 124 tests in 46.266s, OK.
- `task ci:run` via nice'd commit-msg hook: ✅ All CI checks passed (10.27s). Conventional commit, formatting, leaks and docket checks passed. Main checkout `docket check`: `{"valid":true,"errors":[]}`. `git diff --check` clean.

Not verified: live global coordinator. No deployment performed. Coordinator owns publication and ticket close-out; ticket in progress. Pre-existing untracked `.pi/` left alone.
