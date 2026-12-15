## Summary

```diff
- The global coordinator was blocked at the end of every turn by the same reminder about approved
- tickets in repos that have no coordinator of their own, although it may not act on them.
+ The global coordinator is blocked once per distinct list of findings, then can end its turns
+ until that list changes (a ticket, a stale hold or an unread build report is added or removed).
  A repo's own coordinator is still blocked every turn until it launches, holds or asks.
```

The hook remembers one fingerprint per terminal in a small file under the user state folder
(`$XDG_STATE_HOME/claude-hooks/stalled-go/`), outside every repo.

## Try it

Nothing for you to run. After merge the global coordinator should mention the three form-engine tickets once
more at most, then stop repeating them.

## Evidence

**Before:** the reminder fired three turns in a row for `fe-irb.2`, `fe-irb.3` and `fe-lwp.19`, on turns
unrelated to form-engine. The hook said "Notify the owner once" but kept no record of having done so.

**After:** replay with stand-in tools and a scratch state folder, same ticket each time:

```
Global 1: {"decision": "block", "reason": "Notify the owner once; leave these actions to the repo coordinator. ..."}
Global 2: (empty: the turn ends)
Repo 1:   {"decision": "block", "reason": "Stalled Go tickets: ..."}
Repo 2:   {"decision": "block", "reason": "Stalled Go tickets: ..."}
```

- `python3 -B -m unittest discover -s agents/claude-hooks`: 124 tests, OK (rerun by the coordinator on the
  branch). `task ci:run` passed.
- Tests cover: same list twice, a changed list, a list that empties and returns, age-only changes on a hold,
  two terminals, an unreadable or corrupt state file, and a check that fails part way.

**Not verified:** the live global coordinator. Known limit: if one of the checks keeps failing for a routed
repo, the hook does not record the list and keeps reminding, by design (a failed check must not hide work).

## Merge Danger

**Door:** two-way. Revert restores the old behaviour; the state files are harmless leftovers.

**Blast Radius:** the end of every coordinator turn on this machine runs this hook. Only the global
coordinator's path changes; no registered command changes, so nothing needs re-registering or restarting.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
