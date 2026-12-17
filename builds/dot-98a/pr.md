## Summary

```diff
- A coordinator scoped to one initiative could merge like the repo coordinator.
- Starting one would also have locked out the repo coordinator: the guards saw two
- coordinators in one checkout as a conflict and refused both launches, holds, pushes and merges.
+ Scope (the Herdr label scope=<epic id>) is part of a session's identity.
+ Two coordinators conflict only when they share a checkout and the same scope.
+ A scoped coordinator's gh pr merge is refused before any approval lookup:
+ "Only the repo coordinator merges. Hand the approved pull request to it with a docket note."
```

A scoped coordinator keeps every other coordinator command (launch, publish, retire). No scope label means
the repo coordinator; a malformed scope never counts as the repo coordinator. The repo coordinator, the
global coordinator and sessions outside Herdr merge exactly as before.

## Try it

Nothing to run until docket and skills can start an initiative coordinator. Then: start one for an epic,
approve one of its pull requests, and see the repo coordinator merge it while the initiative coordinator
says it handed it over.

## Evidence

**Before:** with stand-in sessions, a repo coordinator and a `scope=A` coordinator in one checkout were both
"conflict"; seven malformed scopes counted as a coordinator; a scoped merge got the generic conflict message.

**After**, the branch's guard:

```
scoped coordinator, gh pr merge:   BLOCKED: Only the repo coordinator merges. Hand the approved pull request to it with a docket note.
repo coordinator, no approval:     BLOCKED: No approval on record for https://github.com/example/project/pull/42. ... (unchanged)
both in one checkout:              coordinator (scope A) and coordinator (no scope), neither conflict
```

- Coordinator's own check against the real Herdr: the dotfiles, skills and docket coordinators resolve as
  coordinators with no scope, the global coordinator as global, the build as neither. The 26 adversarial
  commands from dot-rv6 and the 30 owner-request refusals from dot-hew give the same results as the live guard.
- The scoped merge makes no `gh` or `docket` call. The build also found and fixed a case where
  `gh pr merge --subject --help` was treated as a help request and skipped the role check.
- `task ci:hooks` (186 tests) and `task ci:run` pass.

**Not verified:** a real scoped coordinator (none can be started yet), a real merge through the changed path
(the next approved pull request here exercises the repo-coordinator side), macOS.

## Merge Danger

**Door:** two-way. Revert restores the lockout described above, so revert only while no scoped coordinator
is running.

**Blast Radius:** every coordinator-only command and every merge on this machine as soon as the main checkout
syncs. If identity were wrong, the repo coordinator could be refused merges until reverted from a human
terminal. With a second coordinator in the checkout, each listed command costs one more Herdr read. No
registered command changes; nothing to re-register or restart.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
