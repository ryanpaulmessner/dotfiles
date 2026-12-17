---
id: dot-hal
title: "Owner guard does not cover Claude Code file tools (Edit and Write)"
type: bug
status: closed
priority: 2
parent: null
blocked_by: []
related: ["dot-9tp"]
supersedes: []
discovered_from: dot-xty
labels: []
created: 2026-12-13
closed: 2026-12-13
close_reason: "Merged in pull request 63 (owner approved, dot-q-9cbc3cd0107166db) and registered with task claude:hooks. Verified live in the coordinator's running Claude session: a scratch file containing the owner flag text was written; a Write under questions/ was refused by block-file-write.py."
---

Found by the dot-xty build, 2026-12-13: `agents/claude-hooks/docket-owner.py` accepts only shell command input and exits 1 on Claude edit events. Pi calls it through a separate `check-file.py` adapter that uses `writes()`. So in Claude Code a write to a docket record (top-level `questions/`, `steps/`, the go, hold and build-limit stores, the docket config) through the Edit or Write tool is not checked; only Bash commands are.

## Acceptance
- [ ] A Claude Code PreToolUse adapter for Edit and Write (and NotebookEdit if it can reach these paths) passes the target path to the same `writes()` rule pi uses.
- [ ] Tests through the adapter: a record write in a configured repo and a linked worktree is refused; a write under `builds/` or a source folder named `questions` passes.
- [ ] Registered through the fragment dot-xty adds; AGENTS.md "Claude shell hook" updated (it currently says the hook cannot see file tools).

## Notes
- 2026-12-13 user: 2026-12-13 coordinator: adapter (88ce245) passes the edit's text into writes() as pi's adapter does, so it inherits the false positive in dot-qgq (prose that names records or the owner flag is refused). Do not register it for Claude Code until dot-qgq is fixed or the adapter stops passing content.
