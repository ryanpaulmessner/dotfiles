## Summary

```diff
- On macOS 35 guard tests failed, so the Mac's fork could not take upstream (its commit hook runs them).
- Two were real guard bugs on the Mac: quoted message text in && chains and quoted heredocs were refused,
- and scratchpad scripts were judged wrongly because cd turns /tmp into /private/tmp.
+ The guard reads shell operators from the command text when the Mac's older shfmt (3.13.1) gives numbers
+ instead of strings, and treats /private/tmp as /tmp for the Claude scratchpad only.
+ The lint-approval tests keep the test runner's Python on their isolated PATH.
```

Same allow or refuse decisions on both platforms; no change expected on the desktop, whose pinned shfmt
3.14.1 already gives strings. Links inside the Claude scratch tree are still checked, not followed as aliases.
Unblocks dot-iiz (bringing the `~/.local/bin` fix to the Mac's fork).

## Try it

Nothing new to run on the desktop. After merge the coordinator retries the upstream merge into the Mac's
fork; its commit hook should pass this time.

## Evidence

**Before**, on the Mac (throwaway clone of upstream master, Homebrew Python first): 20 lint-approval tests
failed with "Guards need Python 3.14 or newer"; 10 message tests were false refusals; 6 scratch tests were
2 false refusals and 4 missed refusals.

**After**, at this head:

```
Mac      task ci:run    ✅ All CI checks passed
Mac      task ci:hooks  Ran 194 tests ... OK
Desktop  task ci:run    ✅ All CI checks passed
Desktop  task ci:hooks  Ran 194 tests ... OK
```

- `hook-python.sh` itself was fine: under the Mac's PATH it picks Homebrew's `python3.14`.
- The only places the guards read shfmt operators are the two in `docket-owner.py` that changed.
- New tests cover mixed `/tmp` and `/private/tmp` spellings, a disallowed scratch alias, and allowed and
  protected append heredocs.

**Not verified:** a live Claude session on the Mac using these guards (the Mac still runs the older
checkout until the fork takes upstream).

## Merge Danger

**Door:** two-way. Revert restores the macOS failures; the desktop is unaffected either way.

**Blast Radius:** the owner-record guard on every Bash command once the checkout syncs. A wrong operator read
could let a chained command through as message text; tests cover chains, redirects and computed paths on both
platforms. No registered command changes.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
