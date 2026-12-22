## Summary

When the shell guard refuses a command because Herdr identity is unknown, `role_commands.py` now says: “Herdr identity unknown: lookup timed out or failed; retry the command.” The command is still blocked. Owner chat, conflicting identity, and scoped merge refusals keep their existing wording.

`test_roles.py` exercises a coordinator's listing timeout through the shell hook. `test_merge_approval.py` updates the two unknown-identity expectations and still requires exit 2 and the exact refusal. Approval checks are unchanged.

Tickets: dot-apt

## Evidence

- **Before:** `python3 -m unittest test_roles.ShellRoles.test_coordinator_listing_timeout` from `agents/claude-hooks` failed on the refusal text. The hook blocked the hold but said `coordinator-only`.
- **After:** `python3 -m unittest test_roles` passed all 20 tests. The focused rerun of the timeout, restricted and unrestricted roles, and the two affected merge tests passed all 5 tests. Owner chat still gets `coordinator-only`; a coordinator with a working probe can run hold commands.
- **Live timing:** `hc machine ls` showed `my_mac` unreachable and `work_mac` connected. With Herdr 0.1.23, five `hc ls --label role=coordinator --json` calls each exited 0 with nine rows. Times were 63, 10, 11, 9, and 85 ms, all below the 2 s limit. A read-only call to `coordinator.identity()` for the live repo coordinator resolved `coordinator` in 14 ms while `my_mac` was still unreachable. The incident's intermittent stall did not recur. `hc ls --help` exposes no local-only switch, and this probe gave no reason to change the listing or its timeout.
- **Final gates:** Herdr terminal `t6d7` exited 0. Output: `check_gate dot-apt: ok` and `gates fix/dot-apt-identity-timeout: ok`. `builds/dot-apt/gates.json` records both commands below exiting 0 on `8d616795651d4afed7047349cc028190c5cafe73`. The second command requires the house-guard suite's `all ok` line, so a missing Node or skills checkout cannot count as a pass.

```sh
task --concurrency 4 ci:run
output=$(task --concurrency 4 ci:hooks 2>&1) || { printf "%s\n" "$output"; exit 1; }; printf "%s\n" "$output"; printf "%s\n" "$output" | grep -Fx "all ok"
```

There is no preview. The installed hook was not changed; the tests run the worktree's hook with a disposable checkout and an `hc` stand-in.

## Merge Danger

**Door:** Two-way. Reverting restores the old wording.

**Blast Radius:** Diagnostic. The change does not alter which commands the shell guard permits or blocks.

## Review notes

- **Standards:** No findings. The change reuses the existing shell-hook test seam and adds no runtime lookup or retry.
- **Spec:** Fixed the two stale merge-test expectations with coordinator approval. The tests still require refusal. No open findings. The live timing did not establish the cause of the original stall, so the lookup remains unchanged.
- **Risk:** No findings. The refusal branch changes only the message. The shell-hook tests verify exit 2 for unknown identity and the existing merge-approval outcomes. This was not deployed to the live hook.
