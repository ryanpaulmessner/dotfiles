## Summary

```diff
 ci:hooks
+  deps: ci:house-guard:test
 ci:run
+  ci:house-guard:when-hooks-staged   # only if agents/claude-hooks/ or agents/claude-hooks.json is staged
+ci:house-guard:test
+  no node                -> "skip house-guard:test: node is not on PATH"
+  no skills checkout     -> "skip house-guard:test: no skills checkout (... set SKILLS_DIR)"
+  else HOUSE_GUARD_HOOKS_DIR=<this checkout>/agents/claude-hooks node <skills>/pi/house-guard/test.ts
```

Tickets: dot-sj8

dot-78e narrowed the commit guard's protected scripts and broke skills' house-guard test, which drives these hooks. Nobody noticed until a skills build hit it. dotfiles' hook checks now run that test against the hooks being committed, so a change like that fails before it merges.

## Evidence

- **Break caught:** with `'scripts/gate.sh'` removed from `SCRIPTS` in `lint-approval.py`, `task ci:house-guard:test` exits 201 with `3 FAILED` (`block bash git commit -m fixture add/edit/delete scripts/gate.sh`). Restored, it prints `all ok` and exits 0.
- **Skips:** `SKILLS_DIR=/nonexistent/skills` prints the "no skills checkout" line; with no node on PATH it prints the node line. Both exit 0.
- **Scoping:** with nothing staged, `ci:run` doesn't run the test. With a hook file staged, it does.
- **Gates:** `ci:hooks` (200 tests plus `all ok`), `ci:run` and `ci:fmt:check` pass at df7bc93.
- **Known flake, filed separately as dot-mvx:** one of three staged `ci:run` runs failed one allow case (`docket dep rm ...`). The guard gives its shell parser 1 second and refuses on timeout, so a slow start under load blocks a legitimate command. That's a guard bug this check now exposes; it isn't caused by this change.

`SKILLS_DIR` defaults to `~/dev/utils/skills`. On GitHub's runners there's no skills checkout, so the test skips there. It runs on dev machines at commit time.

There is no Try it section: this only changes which checks run.

## Merge Danger

**Door:** two-way

**Blast Radius:** hook commits

Commits that touch `agents/claude-hooks/` now depend on the local skills checkout's test passing. A red skills main, or the dot-mvx flake, can block them until fixed.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
