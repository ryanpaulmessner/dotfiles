## Summary

```diff
  A Claude Code coordinator is already stopped once per turn while a Go ticket is stalled.
+ It is now also stopped while its repo has a stale hold (parked over an hour, waiting on neither
+ the owner nor an open ticket) or a finished build report nobody has read.
+ One block lists everything, with the accepted moves for each kind.
+ The two checks fail independently: one being unavailable no longer hides the other's findings.
```

The hook reads `stale_holds` and `unreported` from the dispatch skill's `go-state.py` under
`$HOME/.claude/skills`. A missing script, a failed read or a timeout allows the stop with one line on stderr.

## Try it

Nothing to install: the hook runs from the main checkout, so it is live for coordinator sessions as soon as
this merges. A coordinator that tries to end a turn with a stale hold sees:

```
Stale holds:
demo-2 (95 minutes): waiting for logs
Do it yourself, check the fact directly, or file an owner step and re-hold with --waits-on owner.
```

## Evidence

**Before:** four dotfiles holds sat for 16 hours with no open owner step behind them, and a finished build
report went unread for 90 minutes; nothing stopped the coordinator ending its turns.

**After:**

- `python3 -B -m unittest discover -s agents/claude-hooks`: 103 tests, OK (rerun by the coordinator). New
  cases: stale hold, unreported report, both plus a stalled ticket, exits 0, 3 and 4, exit 1, missing script,
  unreadable output, timeout, and each check failing while the other still reports.
- `task ci:run`: all checks passed.
- Coordinator ran the branch's hook against the live dotfiles checkout while this build's own report was
  still unreviewed. It blocked in 1.0 seconds with:

```
Unreported builds:
dot-zjd: <main checkout>/builds/dot-zjd/report.md
Read each report and review the build.
```

**Not verified:** a block inside a real Claude Code turn, a real stale hold, and the global coordinator's
routing against live state (fixtures only).

## Merge Danger

**Door:** two-way. Reverting this commit restores the stalled-ticket-only hook; no registration change.

**Blast Radius:** every Claude Code coordinator session on this machine, immediately on merge. A wrong block
costs one extra turn, since it fires at most once per turn.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
