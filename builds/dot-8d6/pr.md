## Summary

```diff
+ A Claude Code coordinator that ends its turn while a Go ticket has no build, hold, ask,
+ review or blocker is stopped once and shown each stalled ticket with the three ways out.
+ The global coordinator gets the same list for the fallback repos routed to it.
  The existing recorded-asks hook behaves as before; both hooks now share one coordinator check.
- pi coordinators are not covered (owner's pick, dot-q-cc0e8ec0a06d2bea).
```

`stalled-go.py` trusts `docket stalled --json` and counts only tickets it marks `stalled`. It allows the
stop, with one line on stderr, when docket is missing, fails, times out, or reports checks it had to skip.

## Try it

Nothing to try before merge: the hook only runs once registered from the main checkout. After merge the
coordinator runs `task claude:hooks`; from then on a coordinator session with a stalled Go ticket sees this
when it tries to end a turn:

```
Stalled Go tickets:
demo-1: Task 1
For each ticket: launch a build, record a hold with a reason, or file the question or owner step it awaits.
```

## Evidence

**Before:** no check; a coordinator could end any number of turns with Go tickets nothing was moving.

**After:**

- `python3 -B -m unittest discover -s agents/claude-hooks`: 96 tests, OK (build worktree, rerun by the
  coordinator). Covers stalled, clean, mixed, skipped checks, docket absent, exit 2, malformed output,
  timeout, continuation, non-coordinator sessions and both global routing shapes.
- `task ci:run`: all checks passed.
- Coordinator ran the new script against the live dotfiles checkout (one ticket building, four held):
  no output, exit 0, 0.4 seconds.
- Build replayed both registered Stop commands through a scratch home: stalled fixture blocks with the
  text above; clean fixture prints nothing.

**Not verified:** the registered hook inside a real Claude Code session, and global routing against the
live global coordinator (fixtures only).

## Merge Danger

**Door:** two-way. Removing the entry from `agents/claude-hooks.json` and rerunning `task claude:hooks`
turns it off.

**Blast Radius:** every Claude Code coordinator session on this machine once registered. A wrong block
costs one extra turn, since it fires at most once per turn. `recorded-asks.py` was refactored to share
`coordinator.py`; its tests pass unchanged.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
