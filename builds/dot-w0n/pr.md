## Summary

```diff
- The end-of-turn reminder for coordinators silently skipped two of its three checks: holds gone
- stale and build reports sitting unread. It logged one line nobody sees and let the turn end.
+ Both checks run again. The hook starts the skills wake-up script so that it can import its
+ helper from its own folder, still ignoring Python environment settings and the user site.
+ A new test runs the real installed script the way the hook does, so this cannot break quietly again.
```

Cause: the wake-up script began importing a helper from its own folder (skills change sk-e4y); the hook
started it with `-I`, which hides that folder. The hook's tests used a stand-in script, so they kept passing.

## Try it

Nothing for you to run. After merge, coordinators that have a stale hold or an unread build report are
stopped at the end of a turn with that finding again, the global coordinator included.

## Evidence

**Before:** `python3 -I` on the installed wake-up script ends in
`ModuleNotFoundError: No module named 'house_toml'`; the hook logged `go-state.py check unavailable.`

**After:** scratch coordinator stop with the real installed script and a stale hold present:

```
{"decision": "block", "reason": "Stale holds:\ndemo-1 (... minutes): waiting for logs\nDo it yourself, check the fact directly, or file an owner step and re-hold with --waits-on owner."}
```

- The new real-script test and the stand-in sibling-import test both failed before the change and pass after.
- `python3 -B -m unittest discover -s agents/claude-hooks`: 125 tests, OK, real-script test ran (rerun by the
  coordinator on the branch). `task ci:run` passed.

**Not verified:** a live coordinator's turn end, an unread report with the real script (stand-in only), macOS.
The real-script test skips where the skills checkout is absent, and `task ci:run` does not run the hook
tests at all, so CI does not guard this; the hook suite is the gate.

## Merge Danger

**Door:** two-way. Revert restores the previous start flags.

**Blast Radius:** the end of every coordinator turn on this machine. Reminders that were silent will start
appearing. No registered command changes; nothing to re-register or restart.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
