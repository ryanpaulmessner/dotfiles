## Summary

```diff
 agent_path()   # PATH for the macOS launchd agent
   for docket, hc:
-    put the folder of `command -v` first
+    put the folder of `command -v` first, unless it is under */shims/*
-  /opt/homebrew/bin /usr/local/bin ~/.local/bin <asdf>/shims ~/.cargo/bin /usr/bin ...
+  ~/.cargo/bin ~/.local/bin /opt/homebrew/bin /usr/local/bin <asdf>/shims /usr/bin ...
```

Tickets: dot-l7a

This ports the work Mac fork's commit 05010ce (its dot-j7b). On a Mac where `docket` or `hc` resolves to a version-manager shim, the launchd agent put that shim's folder first. That is the same shadowing that left the desktop watcher reading nothing until PR 108. Cargo's `docket` and `~/.local/bin`'s `hc` now come before any shim folder.

## Evidence

- **Before:** with only the fork's tests applied, `test_docket_from_a_version_manager_shim_is_not_used` and `test_cargo_and_local_bin_precede_version_manager_shims` fail (`FAILED (failures=2)`).
  **After:** `Ran 25 tests ... OK (skipped=1)`, and `shellcheck` is clean.
- `test_plutil_rejection_stops_before_bootstrap` passes before and after. It guards existing behaviour: the old fixture PATH had no `plutil`, so the lint branch never ran in tests.
- The work Mac coordinator ran the change on a real Mac. Launchctl list parsing, bootstrap and bootout order, and bash 3.2 needed no change.

There is no Try it section: nothing changes on this desktop. The Mac picks this up on its next upstream sync, before it enables the watcher.

## Merge Danger

**Door:** two-way

**Blast Radius:** macOS agent

This only affects the PATH rendered into the launchd agent at install time on macOS. The systemd unit is untouched.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
