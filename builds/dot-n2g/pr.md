## Summary

```diff
 [Service]
 Type=simple
+Environment=PATH=%h/.cargo/bin:%h/.local/bin:/usr/local/bin:/usr/bin
 ExecStart=/usr/bin/python3 -I %h/.agents/skills/dispatch/scripts/recheck.py --all --watch --interval 900
```

Tickets: dot-n2g

After you enabled it, the recheck service showed as running, and `task doctor` was green, but every docket call it made failed:

```
recheck: mise ERROR No version is set for shim: docket. Run `mise use -g rust@stable` ...
```

The systemd session's PATH puts mise's shims ahead of `~/.cargo/bin`. A leftover mise shim named `docket` shadows the real binary, which `task docket:install` puts in `~/.cargo/bin`, and the shim fails in any folder without an active Rust version. The unit now sets its own PATH, so `docket` (cargo) and `hc` (`~/.local/bin`) are found no matter what the session PATH says. The Mac agent already lists `~/.cargo/bin` in its PATH.

## Try it

After merge and `git pull`, in a terminal in `~/dev/dotfiles`:

1. `task dot:dispatch-recheck-enable` reinstalls the unit and restarts the service.
2. `journalctl --user -u dispatch-recheck.service -n 5` shows no `mise ERROR` lines after the restart.
3. `task doctor` still shows `✅ dispatch-recheck.service is enabled and running`.

## Evidence

- **Before:** a transient systemd unit (`systemd-run --user`, working directory `/`) without the line resolved `docket` to `~/.local/share/mise/shims/docket`, which printed `mise ERROR No version is set for shim: docket`. This matches the live service log.
  **After:** the same transient unit with the line resolved `~/.cargo/bin/docket`, whose `docket coordinator --json` returned the coordinator map, and `~/.local/bin/hc`.
- New `test_unit_sets_its_own_path` failed before the fix (`errors=1`, no `Environment` key) and passes after. `Ran 21 tests ... OK (skipped=1)`.
- `systemd-analyze --user verify` on the unit: exit 0.
- `task ci:run`: `All CI checks passed` (commit hook, at 438ee2f).

## Merge Danger

**Door:** two-way

**Blast Radius:** recheck service

This only affects the installed recheck service, and only after you rerun the enable task. The service no longer inherits the session PATH, so a future tool it needs outside these four folders has to be added here.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
