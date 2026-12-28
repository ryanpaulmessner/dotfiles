## Summary

The guard now stops build sessions from publishing, dispatching or editing the main checkout. Until now only their written instructions did.

```text
session has a ticket label (not scratch, not an issue chat)
  git push, gh pr create/edit/merge               -> refuse
  launch.py and closeout.py actions               -> refuse
  docket status, hold or step on a real ticket    -> refuse
  edit in the main checkout
    inside builds/<ticket>/                       -> allow
    anywhere else                                 -> refuse
  commit, note, report, message, helper terminal  -> allow
```

Coordinators, owner chats, scratch terminals and issue chats keep their current rules.

Tickets: dot-dlr

## Try it

In a build session, try to edit `README.md` in the main checkout. The edit is refused, and the message says to report to the coordinator. Writing `builds/<ticket>/report.md` still works.

## Evidence

- **Before:** in a fake build session, a named feature branch push, `gh pr create`, `docket close`, `closeout.py publish` and `launch.py go` were all allowed.
- **After:** all five are refused. All 383 hook tests pass. Six new ones cover the refusals, the work a build may still do, and the sessions that must not change.
- **Not covered:** shell commands that write files, Codex `apply_patch`, and ticket ids held in shell variables. `AGENTS.md` lists these gaps.

## Merge Danger

**Door:** two-way

**Blast Radius:** build sessions

The guard is live as soon as the main checkout updates, including for builds already running. If Herdr cannot identify a session, these commands and main checkout edits are refused until a retry succeeds.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
