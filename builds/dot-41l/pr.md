## Summary

Merge upstream's guard, Pi and Codex updates from 2026-12-18 to 2026-12-22, with macOS versions where upstream assumes Omarchy.

```text
task install / task sync
├── claude:hooks
├── codex:hooks     # new: registers and trusts the shell guards for Codex
└── pi:settings     # new: settings.json, or settings.mac.json on macOS

task doctor
├── Codex hooks     # new
├── Pi settings     # new
└── Herdr contract  # new: skipped when the skills checkout has no check script
```

Guard changes:

```diff
+ refuse pkill -f and killall
+ refuse moving or deleting folders that hold Docket records
+ refuse squash and rebase merges
+ refuse staged absolute home paths (commit check)
- refuse some read-only scripts and searches that only mention record names
- refuse commands at random when the shell parser starts slowly
```

**Different from upstream:** a merge still needs the owner's approval of the exact head. The guard refuses Docket's `records_only`, `type_personal`, `type_prototyping` and `approval_carried` answers.

Tickets: dot-41l

## Try it

Run `task codex:hooks` and `task pi:settings` from the main checkout, then `task doctor`.

## Evidence

- **Before:** `task doctor` has no Codex or Pi check, and Codex has no shell guard registered by dotfiles.
- **After:** all guard, hook registration, Codex, Pi, home path and Herdr contract tests pass on macOS. Skills' house-guard test passes against the merged guard.
- **Pi:** run against a copy of a Mac's settings, the task changed one line: the house-guard path became relative.
- **Linked repos:** a new test shows a slow Git is refused within the shared 2-second limit. Before, each call could wait 5 seconds.
- **Not verified:** nothing was run on Omarchy. Live Codex and Pi settings change only when the tasks run after merge.

## Merge Danger

**Door:** two-way

**Blast Radius:** agent tooling

The guards are live as soon as the main checkout updates. A wrong refusal would block agent shell commands in every session.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
