---
id: dot-qgq
title: "Owner guard refuses a file edit whose text mentions the owner flag"
type: bug
status: closed
priority: 1
parent: null
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-13
closed: 2026-12-13
close_reason: "Merged in pull request 58 (owner approved, dot-q-f8a6225c2efe3ec5). Live in the main checkout: docket-owner.py exports file_write; hooks suite OK there. Adapters switch separately (skills; dot-hal)."
---

From the skills coordinator, 2026-12-13. pi's house guard (skills repo, pi/house-guard/check-file.py) hands docket-owner.py the text of a file edit as a token. Any edit text containing '--owner' is refused with 'ask the owner through a docket question', even prose in a file outside tickets, questions and steps.

Repro: an edit adding the text 'docket check --clean-go --owner' to skills/tickets/SKILL.md is refused; the same edit without the flag is allowed. This blocks builds from editing docs and skills that mention the flag.

Same family as dot-9tp (prose read as a write destination) and dot-sm9: the guard should judge where a write goes and what command runs, not what the written text says.

## Acceptance
- [ ] Reproduce through the hook entry point with a file-tool edit payload.
- [ ] For file edits, only the destination path decides: an edit is refused when the path is a protected record (questions, steps, the go, hold and build-limit stores, the docket config), whatever its text. Edit text is never scanned for flags.
- [ ] The owner flag is refused only as an argument of a docket command that would actually run (shell commands), as today.
- [ ] If the fix needs a change in how the skills repo's check-file.py calls the guard, say exactly what and report it to the skills coordinator; do not edit the skills repo.
- [ ] Tests: the repro passes; an edit to a questions file is still refused; a shell command running docket with the flag is still refused.

## Notes
- 2026-12-13 user: 2026-12-13 from skills coordinator t75: also reproduced through pi's check-file.py: an edit to skills/tickets/SKILL.md whose text is the front-matter line 'description: Use for tickets, doc paths, docket questions, steps, go marks, capacity or stages.' is refused. Prose naming records trips it, not only the owner flag; the path is not under tickets/, questions/ or steps/. dot-hal's Claude adapter passes edit text to writes() the same way pi does, so it inherits this.
