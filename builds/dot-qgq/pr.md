## Summary

File tools (pi's edit and write, and soon Claude Code's) handed the guard the text of an edit as if it were a shell word, so prose that named records tripped it: an edit to a skill file containing `tickets` and the word `go` was refused. This adds a path-only entry point for file tools.

```diff
 agents/claude-hooks/docket-owner.py
+  file_write(path, cwd)        # for file tools: decides on the destination only, never the text
+    refuse: the docket config; the go, hold, build-limit and migrated stores of a configured repo;
+            anything under a configured checkout's top-level questions/ or steps/
+    checks both the path as written and where it resolves, so a link cannot hide a record
   writes(words, cwd)           # shell commands: unchanged
```

Nothing calls `file_write` yet. Two one-line adapter changes follow: pi's `check-file.py` in the skills repo (exact lines are in the report, forwarded to the skills coordinator) and the Claude adapter in dot-hal.

## Try it

Nothing changes for a user until the adapters switch. After they do: in a pi build, edit a doc so it contains `docket check --clean-go --owner`; it should save. An edit to a file under `questions/` in a docket repo should still be refused.

## Evidence

- **Before:** the real skills `check-file.py` against this guard, with an edit to `skills/tickets/SKILL.md` whose text is the ticket's two repro lines, exits 1 (`ask the owner through a docket question`). The trigger was `tickets/` in the path plus the word `go` in the text.
  **After:** with the adapter replacements applied in memory, both adapters pass 9 of 9 cases: the repro texts and empty text against the skill file (allowed), `questions/q.md` and the active config (refused).
- New subprocess tests cover the stores, linked worktree steps, a scratch repo, nested source folders named `questions`, symlinks in both directions and a resolution loop. A shell command running docket with the owner flag is still refused; every existing test is unchanged.
- `python3 -B -m unittest discover -s agents/claude-hooks`: 64 tests, OK. `task ci:run`: `✅ All CI checks passed`. Both re-run by the coordinator, who read the diff.
- **Not verified:** the live adapters (not switched yet). File tools lose the old rule that refused a ticket edit mentioning go; go marks now live in the go store, which stays protected by path.

## Merge Danger

**Door:** two-way

**Blast Radius:** none

An added function with no caller. It must be live in the main checkout before pi's adapter switches, or pi's file edits fail closed.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
