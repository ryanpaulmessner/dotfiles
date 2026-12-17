## Summary

Merge upstream through `84ac2d8` without changing this fork's own settings (dot-4dg).

```text
guards      sessions with an epic scope cannot merge; merge checks accept Docket's approved_at field
            upstream's Mac fix replaces this fork's equivalent one in docket-owner.py
Stop hook   stalled-work reminders cover only the coordinator's own queue, on every turn with findings
zshenv      SSH commands can find programs in ~/.local/bin
```

Every upstream commit is included. This fork keeps its system Bash fix, its role checks on launch `go` and `restart`,
and the tests for both.

## Evidence

- Three files conflicted and were resolved: `role_commands.py`, `docket-owner.py` and `test_lint_approval.py`.
- The fork's own Mac guard tests pass against upstream's version of the fix.
- **Before:** a non-interactive zsh without `~/.local/bin` on PATH did not add it.
  **After:** it adds the entry once. Interactive shells and existing entries keep their order.
- `task ci:hooks` and `task ci:run` ran on the merged commit before publishing.

No new coordinator session was started to try the scope rules.

## Merge Danger

**Door:** two-way. Revert the merge commits.

**Blast Radius:** moderate. The guards and Stop hook apply to future agent sessions, and `zshenv` runs in every zsh.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
