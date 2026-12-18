---
id: dot-krt
title: "Make the guard tests pass on macOS so the Mac can take upstream"
type: bug
status: closed
priority: 1
parent: null
blocked_by: []
related: ["dot-iiz"]
supersedes: []
discovered_from: null
labels: []
created: 2026-12-17
closed: 2026-12-17
close_reason: "Merged in PR 104 (84ac2d8). Guards read numeric shfmt operators and treat /private/tmp as /tmp for the scratchpad; lint tests keep the runner's Python. ci:run and ci:hooks pass on macOS and Omarchy; live owner-guard tests pass."
---

## For you
The Mac can't take the latest dotfiles. Its commit check runs the guard tests, and 35 of them fail on macOS, so the upstream merge into the work fork is refused. Until this is fixed, the Mac stays behind: no `~/.local/bin` fix for SSH commands (dot-iiz) and none of the guard changes since 2026-12-16. After the fix, the guard tests pass on the Mac and the fork can take upstream again.

## Why now
Found on 2026-12-17 while bringing PR 103 (dot-iiz) into the Mac's fork, as you chose on dot-q-00a50d96b6a13a38. The coordinator merged `upstream/master` (ee179b1) into a branch off the fork's master on the Mac. The merge itself had no conflicts. The commit hook's `task ci:run` failed, so the merge was undone and the Mac checkout left as it was (8b26d3c). Every guard PR so far said "Not verified: macOS". The full failure log is in the coordinator's scratch (`mac-ci-fail.txt`); summary below.

## Touches
`agents/claude-hooks/` code and tests (and `hook-python.sh` if needed), two groups:

1. `test_lint_approval.py`, 20 failures: the hook under test exits with "Guards need Python 3.14 or newer". On the Mac, Python 3.14 is `/opt/homebrew/bin/python3.14`. The tests (or `hook-python.sh`) run with a PATH that doesn't include Homebrew. Decide whether the tests should keep the caller's interpreter path, or whether `hook-python.sh` should also look in the Homebrew prefix. A live Claude session on macOS has the same exposure if its PATH lacks Homebrew.
2. `test_docket_owner.py`, 16 failures: `test_chained_message_data` (9), `test_message_data` (1) and `test_scratch_script` (6). Quoted message text in chains is refused, and scratch scripts are refused or allowed the wrong way. Likely macOS differences: the temp directories are `/var/folders/...` (and `/tmp` is a link to `/private/tmp`), the scratchpad uid is 504, and `scratch_root` checks ownership and mode. Reproduce on the Mac before changing anything.

## Leaves alone
Guard behaviour on Omarchy (all of `task ci:hooks` must still pass here), docket, skills, and the fork's own commits.

## How to check
On the Mac, in a worktree of upstream master with Homebrew Python available, `task ci:run` and `task ci:hooks` pass. On the desktop both still pass. Then the coordinator retries the upstream merge into the fork (dot-iiz).

## Risk or cost
Medium. These guards decide what agents may run. A fix that loosens a check on macOS must keep refusing the same commands as on Omarchy.

## Visual change
No

## Notes
- 2026-12-17 docket: Backlog: Deferred by request
- 2026-12-17 docket: Backlog: Still in Backlog: no approved epic. Mark go to bring it back.
- 2026-12-17 docket: Backlog: Still in Backlog: no approved epic. Mark go to bring it back.
