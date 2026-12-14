## Summary

Claude Code's Edit, Write and NotebookEdit tools were not checked by the owner guard at all: only Bash was. A Claude session could write a docket question, step or go mark directly. This adds the file-tool guard pi already has.

```diff
+agents/claude-hooks/block-file-write.py     # reads the tool's destination path, asks docket-owner's
+                                            # file_write(path, cwd); the edit text is never read
 agents/claude-hooks.json
+  PreToolUse  matcher ^(Edit|Write|NotebookEdit)$  -> block-file-write.py, 15 s, blocks on failure
 scripts/claude-hooks.py                     # refuses to register if the new script is missing
 taskfiles/ci.yml
+  ci:block-file-write:test
 AGENTS.md                                   # hook table updated
```

## Try it

Merging does not turn it on. After merge the coordinator runs `task claude:hooks` from the main checkout and Claude Code is restarted. Then, in a Claude session in a docket repo: editing a normal file works, including one whose text mentions the owner flag or go marks; writing a file under `questions/` is refused with "ask the owner through a docket question".

## Evidence

- **Before:** no file-tool hook is registered for Claude Code.
  **After (scratch settings and scratch repos):** the two texts that tripped pi's guard in dot-qgq are allowed for `skills/tickets/SKILL.md` (exit 0); `questions/q.md` is refused (exit 2). Linked-worktree and symlink-escape cases refuse.
- Registration tests: exact command, 15 s timeout, block on failure, matcher covers the three tools and not Bash, Read or MCP tools; other hooks in the settings survive; reinstalling is idempotent; a copy missing the new script fails before writing settings.
- `python3 -B -m unittest discover -s agents/claude-hooks`: 70 tests, OK. `task ci:run`: `✅ All CI checks passed`, run with a local executable bit on `backup/first-run.sh` because master's gate is broken until pull request 62 merges. The coordinator read the adapter and registration diff.
- **Not verified:** a live Claude Code session (not registered yet).

## Merge Danger

**Door:** two-way

**Blast Radius:** agents

Once registered, a broken or missing script blocks every Claude file edit (fail closed), like the Bash guards. `task doctor` will report drift between merge and registration.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
