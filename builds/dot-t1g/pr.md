## Summary

The shell guard now refuses `hc kill` on a build terminal that hasn't reported for its current round.

```diff
 role check (owner chat, conflict, unknown identity: unchanged)
+hc kill <address>
+  target has no ticket label, is issue chat or scratch=1 -> allow
+  machine-qualified address                             -> refuse (can't read its records)
+  newest builds/<ticket>/report*.md newer than newest brief*.md -> allow
+  loop.md recovery event with evidence 'hc kill <address>', newer than the brief -> allow
+  otherwise -> "This build has not reported yet. Wait for its [<ticket> report] message,
+               or stop it deliberately with a reason in loop_record.py event."
```

The ticket's main checkout comes from `docket doc path report <ticket> --json`, run from the target terminal's cwd. Gate and scratch terminals (`scratch=1`) stay outside the check, so a hung gate can still be stopped. `hc rm` and `closeout.py retire` cleanup are unchanged.

Tickets: dot-t1g

## Evidence

- **Before:** in the docket repo, a coordinator ran `hc kill` on two design-round builds before they reported, and `retire` then refused for the missing report.
- **After:** `test_roles.py` runs the real hook with stubbed Herdr answers. An unreported build is refused. A build passes once its report is newer than the brief, or once a deliberate-stop event is recorded. A terminal with no ticket label passes, and so does a `scratch=1` terminal with a ticket label. The fix round added the scratch case red first (`2 != 0`), then made it pass.
- `python3 -m unittest test_roles test_merge_approval`: 71 tests OK.
- Gates at 7b42ea5: `task --concurrency 4 ci:run` and `task --concurrency 4 ci:hooks`, both exit 0. `task dot:leaks`: no leaks found.

This merges master after dot-apt (#152). Unknown identity still gets dot-apt's retry message.

## Merge Danger

**Door:** two-way. Reverting restores the previous `hc kill` policy.

**Blast Radius:** narrow. Only a literal `hc kill` through the Claude Code shell guard and pi house-guard is affected. Hook edits are live at merge; `agents/claude-hooks.json` is unchanged, so no restart is needed.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
