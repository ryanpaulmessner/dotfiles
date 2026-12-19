## Summary

Agents can no longer stop processes by matching a name or command line. The shell guard refuses `pkill -f`, `pkill --full` and `killall`, and says to stop a process by its recorded PID with `kill <pid>`. Pi's house-guard runs the same script, so Pi builds get the rule too.

A skills build ran a broad `pkill -f` that matched its own shell and could have killed a coordinator's gate run.

```diff
 check(args)                       # the existing shfmt walk, incl. bash -c, eval, find -exec, wrappers
   if name == 'rm': refuse
+  if killall, or pkill with --full or a short flag cluster containing f: refuse
 ...
-run the walk when the command mentions rm (or merge, plugins, steps, roles)
+run the walk when the command mentions rm, pkill or killall (or merge, plugins, steps, roles)
```

Tickets: dot-5j1

## Evidence

Nothing to try by hand; this only changes what the guard refuses.

- **Before:** the new `PatternKill` tests failed: 12 refusal cases were allowed, including `pkill -f closeout`, `pkill --full x`, `pkill -fx y`, `killall node`, `true && pkill -f x` and `bash -c 'pkill -f x'`.
  **After:** `PatternKill` 2/2 pass; `test_dangerous_shell` 31/31.
- Still allowed: `kill 12345`, `pkill node`, `pkill -x node`, `pgrep -f x`, `echo 'pkill -f x'`, `hc kill t1`.
- Gates at `644d89e`: `task ci:hooks` (220 tests and the house-guard test) and `task ci:run` pass.

Left allowed, for your review:

- Plain `pkill <name>` is still a broad match. The ticket left it allowed; refusing it too is a one-line change.
- `kill $(pgrep -f x)` still works, because `pgrep -f` is a read and stays allowed. Closing that would mean refusing `pgrep -f` inside a `kill` argument. That's not in this change.

## Merge Danger

**Door:** two-way. Revert the commit.

**Blast Radius:** small. It only adds refusals. A command that mentions `pkill` or `killall` now goes through the shfmt walk, so if shfmt can't parse it the command is refused, as for `rm`.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
