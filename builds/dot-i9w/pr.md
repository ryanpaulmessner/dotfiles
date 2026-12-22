## Summary

```diff
 ## Environment (agents/dev-root/AGENTS.md, linked as ~/dev/AGENTS.md)
-  Only pi checks edit and write tools for docket owner records.
+  Claude Code (`block-file-write.py` on Edit, Write and NotebookEdit), pi (house-guard) and agy builds started by
+  dispatch (`agy-hook.py`) check edit and write tools for docket owner records; an agy session started any other way
+  is unguarded.
```

Tickets: dot-i9w

The skills research on sk-0kq.2 found this line out of date. It is the shared instruction file that every agent under `~/dev` reads.

## Evidence

- The live `~/.claude/settings.json` registers `block-file-write.py` under PreToolUse with matcher `^(Edit|Write|NotebookEdit)$`, from `agents/claude-hooks.json`. This repo's own AGENTS.md hook table already shows the same.
- skills `builds/sk-0kq.2/report.md`: `launch.py` installs `pi/house-guard/agy-hook.py` per build worktree and refuses to launch without it, and no global agy hook is installed.
- `task ci:run` passes (commit hook at fba18ca).

There is no Try it section: this is a documentation-only change.

## Merge Danger

**Door:** two-way

**Blast Radius:** docs

Agents read the corrected sentence from their next session.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
