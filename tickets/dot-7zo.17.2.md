---
id: dot-7zo.17.2
title: "Dev-root and dotfiles AGENTS.md: migrate foreman repos to docket first"
type: task
status: closed
priority: 0
parent: dot-7zo.17
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-19
closed: 2026-12-19
close_reason: "Merged in PR 139: dev-root and dotfiles AGENTS.md require moving a foreman-ticket repo to docket as its first work; ui-o-matic's line states the rule without scheduling a move."
stage: "end"
---

## For you
Agents reading the shared ~/dev instructions stop treating foreman tickets as a lasting option: the first work in any repo still on foreman tickets is moving it to docket, before anything else. ui-o-matic's line says docket once it has moved.

## Why now
Skills sk-k6c (retire foreman, P0) depends on this; requested by the skills coordinator on 2026-12-19.

## Touches
- agents/dev-root/AGENTS.md line 33 ("Other repos with tickets/ keep foreman's ticket verbs until cutover"): replace with the rule that the first work in a repo still on foreman tickets is migrating it to docket.
- The same sentence in this repo's AGENTS.md (Tickets section, around line 226).
- agents/dev-root/AGENTS.md line 62 (ui-o-matic): say its tickets are moving to docket; say docket once its migration is done.
- foreman install: dotfiles has no task that installs ~/.local/bin/foreman (checked 2026-12-19: only a comment in taskfiles/dotfiles.yml mentions foreman). Recheck; if one appears, remove it once ui-o-matic is on docket.

## Leaves alone
The tickets skill, the foreman binary on disk, other repos' AGENTS.md.

## How to check
rg foreman over both AGENTS.md files shows only the migration rule and ui-o-matic's status. The live ~/dev/AGENTS.md is linked to agents/dev-root/AGENTS.md, so the change is live once merged.

## Risk or cost
Low: instructions only.

## Visual change
No

## Notes
The ui-o-matic "docket" wording waits on its migration ticket under this epic; file it as a follow-up if it lands later.
- 2026-12-19 user: 2026-12-19T16:13:55-05:00 Build flagged ui-o-matic conflict (2026-12-17 'no ui-o-matic ever' vs ticket's 'moving to docket'). Coordinator: line 62 states the migrate-first rule applies to any new ui-o-matic work, without claiming a scheduled move. Consistent with both owner statements.
