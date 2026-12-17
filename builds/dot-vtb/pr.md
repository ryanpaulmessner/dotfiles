## Summary

Keep the Mac and work configuration while retiring the legacy coordinator entry point (dot-vtb).

```diff
- Dedicated legacy coordinator and tracker fallback
+ Generic coordinator launcher and Docket tracking for configured repositories
+ Optional separate link for shared Claude guards alongside local policies
+ Mac settings included in the Ghostty link plan
```

The shell guard reads both shfmt operator formats, handles the macOS temporary directory and parses under
system Bash. This branch starts at fork PR 1. Newer upstream changes are tracked in dot-4dg.

## Try it

Run `task ci:hooks`, `task ci:run` and `python3 -B scripts/test-dotfile-symlink.py` in the checkout.
The guard and registration suites should pass. The link test uses a disposable home.

## Evidence

Ten message cases failed before the parser fix. All 183 guard tests now pass, including the refusals for
protected writes and owner actions. All 15 registration tests pass. A separate rehearsal preserved local
commands and added the five shared hooks once. The matching skills guard suite passed.

No live registration, fresh session rollout or newer upstream integration was performed.

CI's spelling check failed on the tmux socket name `ihs` in `zshrc`, as it already did on master. The name is now
on the ignore list and the same check passes locally.

## Merge Danger

**Door** is two-way. Revert the code change and restore the saved settings if registration was applied.

**Blast radius** includes shell aliases, future file links and registered agent hooks. Keep the local hook
directory intact. Review registration separately before restarting sessions.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
