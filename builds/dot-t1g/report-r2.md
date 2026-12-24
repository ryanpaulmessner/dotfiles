## Summary

The report guard now leaves `scratch=1` terminals to the existing role policy, even when they also carry a ticket label. A coordinator can stop a hung gate without waiting for the build's report. Builds still need a current report or a recorded `loop_record.py event` of type `recovery` with a reason and matching `--evidence 'hc kill <address>'`.

Merged local `master` at `d80263d`. Unknown identity retains dot-apt's retry message where the role policy refuses a command. Owner chat retains the coordinator-only refusal for ticket-labelled or unreadable targets.

## Evidence

- **Before:** `test_roles.ShellRoles.test_kill_allows_ticket_labelled_scratch_terminal_without_report` failed with `2 != 0` and the unreported-build refusal for `ticket=demo-1, scratch=1`.
- **After:** Six focused shell-hook tests passed after resolving the merge, covering scratch, the four original build cases, and the exact unknown-identity and owner-chat refusals. `docket check` in the main checkout returned `valid: true`.
- **Final gates:** `task --concurrency 4 ci:run` then `task --concurrency 4 ci:hooks`. Both recorded exit 0 at `7b42ea53172e72a841ba780333ced8cce3fc831d` in `gates.json`. Herdr terminal `t6fw` exited 0 and printed `check_gate dot-t1g: ok` and `gates fix/dot-t1g-kill-guard: ok`. The `ci:hooks` process had node on PATH and the skills test file was present, so neither missing-prerequisite skip applied.
- No preview or live kill. The tests submit inert command text to the real hook with stubbed terminal responses. Gate terminals `t6d2` and `t6fw` have both exited.

## Merge Danger

**Door:** two-way. Reverting the hook change restores the previous policy.

**Blast Radius:** narrow. The change concerns literal `hc kill` through the existing shell hook. Scratch terminals are exempt from the report requirement, not from the caller's role restrictions.

## Review notes

- **Standards:** Ready. The scratch exemption sits with the issue-chat exemption. Merge conflict resolution keeps both role decisions in the existing refusal block; no new hook or dependency.
- **Spec:** Ready. Fixed the Important scratch-terminal finding. The report, deliberate-stop and existing cleanup behavior is unchanged. The merge keeps the retry message for unknown identity and the coordinator-only message for owner chat.
- **Risk:** Ready. Machine-qualified build addresses intentionally fail closed before the stop-event check. The hook cannot resolve a remote build's records from the local filesystem, and a recovery event cannot override that refusal. No live or remote kill was attempted.
