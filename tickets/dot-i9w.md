---
id: dot-i9w
title: "Say which tools guard file edits in the shared ~/dev instructions"
type: chore
status: closed
priority: 3
parent: null
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-18
closed: 2026-12-18
close_reason: "Merged in PR 111 at the owner-approved head 3905395; checks and task ci:run passed. Live ~/dev/AGENTS.md (link to agents/dev-root/AGENTS.md) now names Claude Code block-file-write.py, pi house-guard and dispatch-started agy builds as edit and write guards."
---

## For you
The shared instructions every agent reads in ~/dev say correctly which tools guard file edits, so no agent assumes it can write your docket records freely just because it isn't pi.
## Why now
The skills research on sk-0kq.2 (skills `builds/sk-0kq.2/report.md`) found the line stale, and the skills coordinator routed it here on 2026-12-18. Confirmed against the live `~/.claude/settings.json`: `block-file-write.py` is registered on `Edit|Write|NotebookEdit`.
## Touches
`agents/dev-root/AGENTS.md` (linked as `~/dev/AGENTS.md`), Environment section, line 54. Replace "Only pi checks edit and write tools for docket owner records." with: "Claude Code (`block-file-write.py` on Edit, Write and NotebookEdit), pi (house-guard) and agy builds started by dispatch (`agy-hook.py`) check edit and write tools for docket owner records; an agy session started any other way is unguarded."
## Leaves alone
The guards themselves, this repo's own AGENTS.md (its hook table is already correct) and the skills repo.
## How to check
`grep -n 'block-file-write' ~/dev/AGENTS.md` shows the new sentence, and `task ci:run` passes.
## Risk or cost
One sentence in a shared document every agent reads.
## Visual change
No

## Notes
- 2026-12-18 docket: Backlog: Created without an approved epic
