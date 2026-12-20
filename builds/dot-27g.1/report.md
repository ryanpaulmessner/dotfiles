# dot-27g.1 build report

## Changed

`agents/claude-hooks/merge-approval.py` still refuses a blocked pull. It now names the open tickets and says, for example, `Close or resolve the blocking tickets: a-1, b-2. Then retry with a fresh pin.` It rejects a malformed blocked answer as unexpected. `blockers` remains invalid on every other reason. The merge allowlist, head pin check, and flag parser are unchanged.

`agents/claude-hooks/test_merge_approval.py` exercises the shell hook with inert merge commands and a stubbed docket response. Docket's `pull show --help` and its CLI source confirm the version 1 wire shape.

## Evidence

- Red at base: from `agents/claude-hooks/`, `python3 -B -m unittest -v test_merge_approval.MergeApproval.test_blocked_verdict_names_tickets_to_resolve` failed because the hook said `Unexpected approval response` instead of naming `a-1, b-2`. `test_malformed_blocked_verdict_is_unexpected` failed for absent `blockers`, which incorrectly said `No approval on record`. The other malformed cases and `test_blockers_are_exclusive_to_blocked` already refused as unexpected at base. The existing owner, records-only, carried approval, and failed-read checks passed at base.
- Green: from `agents/claude-hooks/`, `nice -n 19 python3 -B -m unittest test_merge_approval` ran 40 tests, `OK`. This covers blocked, malformed, and unavailable answers; the three accepted reasons; wrong head pins; and refused flags.
- `docket check` in the main checkout returned `valid: true`, no errors. `git status --short` was empty after the gates.

## Review against f1143e9220c99be668d7e0bbcb051704f85440f4

### Standards

Ready. No findings. The change follows the existing exact-key validation and uses the existing CLI test fixture. Live hook registration was out of scope.

### Spec

Ready. No findings. The valid blocked answer exits 2 and names the blockers; contradictory or malformed answers and misplaced `blockers` get the unexpected-response refusal. The unchanged outcomes pass before and after. Ticket and Docket changes were out of scope.

### Risk

Ready. No open findings. The new branch always refuses before the approval allowlist. The shell-hook tests prove this at the command boundary, including a blocked answer with `approved: true` and blocker fields attached to previously accepted reasons. An initial run caught the empty-string case; the final validation refuses blank and non-printable blocker names. No live PR was merged or used for testing.

## Final gates

Passing HEAD: `774f375e8bebec2f21dce72893e199fe31884727`.

```sh
(cd "~/dev/dotfiles" && python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate dot-27g.1 --gate 'nice -n 19 task --concurrency 4 ci:hooks' --gate 'nice -n 19 task --concurrency 4 ci:run')
```

The first attempt hit the shell tool's 200-second timeout. The retry at the same HEAD printed `check_gate dot-27g.1: ok` and `gates fix/dot-27g.1-blocked-answer: ok`. `builds/dot-27g.1/gates.json` records both commands in order with exit 0 at that HEAD. The commit hook also printed `All CI checks passed`.

No build work remains. No child terminals or previews were started.
