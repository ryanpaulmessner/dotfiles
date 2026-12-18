## Summary

```diff
 [Service]
 ...
 Restart=on-failure
+TimeoutStopSec=30
```

Tickets: dot-fhe

Omarchy's user manager gives a service 2 seconds to stop (`DefaultTimeoutStopUSec=2s`). On SIGTERM, recheck.py finishes its current sleep step (up to 5 seconds today), so a restart at 13:35 ended in SIGKILL. After skills sk-y8q, it exits at once between passes but finishes a pass in progress first, and a pass can take longer than 2 seconds. With 30 seconds it can exit cleanly.

## Try it

After merge and `git pull`, in `~/dev/dotfiles`:

1. `task dot:dispatch-recheck-enable` reinstalls the unit.
2. `systemctl --user show dispatch-recheck.service -p TimeoutStopUSec` prints `TimeoutStopUSec=30s`.
3. `systemctl --user restart dispatch-recheck.service`, then `journalctl --user -u dispatch-recheck.service -n 5` shows no `stop-sigterm timed out` line.

## Evidence

- **Before:** a transient unit running a stand-in that, like recheck.py, catches SIGTERM and finishes a 5-second sleep, with the default timeout: `State 'stop-sigterm' timed out. Killing.`, `status=9/KILL`, 2 seconds after the stop.
  **After:** the same stand-in with `TimeoutStopSec=30`: `clean exit` 3.5 seconds after the stop, then a normal `Stopped`.
- New `test_unit_gives_a_pass_time_to_finish_on_stop` failed before (`errors=1`) and passes after. `Ran 22 tests ... OK (skipped=1)`. `systemd-analyze --user verify`: exit 0.

## Merge Danger

**Door:** two-way

**Blast Radius:** recheck service

This only affects the installed unit after you rerun the enable task. A hung watcher takes up to 30 seconds to stop, instead of 2.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
