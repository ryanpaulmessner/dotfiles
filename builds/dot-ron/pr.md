## Summary

The hook tests no longer fail at random on a busy Mac.

macOS checks every new executable the first time it runs. The tests wrote new stand-ins for `docket`, `hc`, `gh` and others in almost every case, so on a busy machine a lookup could outlast the guards' time limits.

```diff
 each test
-  write a new executable: docket, hc, gh ...
-  the guard runs it          # first run, checked by macOS
+  link docket, hc, gh ... to one shared script
+  the guard runs it          # already checked
```

Time limits, assertions and the guards themselves are unchanged, and nothing is retried.

This also repairs `test_installed_go_state`. The installed `go-state.py` now calls `docket instruction list`, which that test's stand-in did not know, so every gate in this repo failed.

Tickets: dot-ron

## Try it

Run `task ci:hooks` while the machine is busy. It passes.

## Evidence

- **Before:** on 23 and 24 December, four publish attempts for two unrelated tickets stopped on different hook tests, which then passed alone.
- **After:** three full runs at the same time, 346 tests each, all passed while the load average rose from 18 to 31 on 18 cores.
- **Start time, 60 runs each:** 180 ms (median) for a new executable, 8 ms for one that has already run.
- **Real failures still show:** changing one expected value on purpose made 26 checks fail.
- **Not verified:** not run on Omarchy.

## Merge Danger

**Door:** two-way

**Blast Radius:** tests

Only hook tests and one paragraph in `AGENTS.md` change.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
