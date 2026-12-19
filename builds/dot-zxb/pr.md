## Summary

```diff
 branch-ticket.py   # push check
-  git rev-parse --show-toplevel           (no limit; a hang waited out the hook, then the push was allowed)
+  one GIT_LIMIT = 1 s deadline per run    -> refuse: "git did not answer within 1 second ..."
 docket-owner.py    # owner guard, also loaded by block-file-write.py
-  common(), checkout_record(): git rev-parse, 3 s each, not shared
+  git() helper: one GIT_LIMIT = 2 s deadline shared by every git call in the run
+  timeout -> GitTimeout: "git did not answer within 2 seconds ..." (file tool), unclear-target refusal (shell)
```

Tickets: dot-zxb

This follows dot-mvx (docket and parser limits) and dot-dci (removal parser limit). A hung git can no longer make the guards wait out the 15-second hook timeout. Once git answers, every verdict is unchanged.

## Evidence

- **Before → after:**
  - Hung git, push: **allowed** after a 30 s wait → refused in 1.05 s, naming git.
  - Hung git, record write: 6.06 s with a generic message → 2.04 s, naming git (file tool).
  - Docket and git both hung: 10.05 s → 6.06 s.
- **Tests:** `test_git_limits.py`, with a stand-in `git` that logs each call.
  - Hung push and hung record write: failed before, pass after.
  - Shared limits: two pushes, or two record lookups, can't each get a full limit. A mutation that removes the shared deadline fails exactly these tests.
  - Slow but answering (0.2 s per call): every verdict is unchanged.
  - Missing git: record writes are refused, and a push is allowed, as today.
- **Measured worst case** (docket 3.9 s, shfmt 2.8 s, git 0.55 s per call, all answering): 8.99 s. Theoretical bound with every stage just under its limit: about 13 s plus start-up, inside the 15 s budget but with little margin.
- **Gates:** `ci:hooks` (213 tests plus house-guard `all ok`) and `ci:run` pass at 3f08680.

There is no Try it section: nothing changes unless git hangs.

## Merge Danger

**Door:** two-way

**Blast Radius:** agent guards

A git that takes more than 1 s for a push check, or 2 s in total for the owner guard's lookups, is now refused where it used to wait. Normal `git rev-parse` takes under 1 ms here. A shell-command record write that times out still shows the generic "unclear target" refusal, because the shell wrapper doesn't pass the guard's message through. That's filed as a follow-up.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
