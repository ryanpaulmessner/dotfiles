## Summary

Only owner chat and the repo coordinator can write owner instruction notes. A build can no longer resume itself or close out a stop by writing `[instruction <id> …]` on its ticket.

```diff
 shell guard (Claude Code and pi house-guard)
   candidate filter
+    or '[instruction ' in command or 'instruct.py' in command
   role_commands.checker
+    instruction write?  docket note <ticket> '…[instruction …'
+                        docket update <ticket> --body '…[instruction …'
+                        instruct.py new | outcome | stop
+      unknown identity                          -> "Herdr identity unknown: … retry the command."
+      not owner chat or unscoped repo coordinator -> "Instruction notes come only from owner chat or
+                                                     the repo coordinator. Report to the coordinator instead."
   ordinary notes, quoted messages              -> unchanged
```

Tickets: dot-r2r

## Evidence

- **Before:** from a build session, the hook let through a direct `docket note`, a `docket update --body` and `instruct.py outcome`, each carrying an instruction (the tests failed `0 != 2`).
- **After:** `test_roles.py` covers seven cases: the three refusals from a build; owner chat and the coordinator passing; a build's ordinary note passing; unknown identity getting the retry message; and scoped or wrong-checkout coordinators being refused. In `agents/claude-hooks`, `test_roles`, `test_merge_approval` and `test_dangerous_shell` ran 123 tests, all OK.
- pi: the house-guard suite passed against this checkout (`all ok`). The build also replayed the 11 instruction and ordinary-note cases through pi's registered `tool_call` handler, and all passed.
- Gates at 63b6255: `task --concurrency 4 ci:run` and `task --concurrency 4 ci:hooks`, both exit 0. `task dot:leaks`: no leaks found.
- Not covered: note text that is computed at run time (for example `$(cat file)`) and programs that call docket directly. The guard deters mistakes and injected text. It doesn't prove identity.

Skills asked for this under sk-xr6.79, which waits on this PR.

## Merge Danger

**Door:** two-way. Reverting restores the previous policy. No records or schema change.

**Blast Radius:** guarded shells. A wrong refusal would block owner chat or the coordinator from writing instruction notes, and tests cover both allow cases. Hook edits are live at merge. `agents/claude-hooks.json` is unchanged, so no restart is needed.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
