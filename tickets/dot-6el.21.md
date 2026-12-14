---
id: dot-6el.21
title: "Remove old roadmap, plan and todo text from docs and README"
type: task
status: closed
priority: 2
parent: dot-6el
blocked_by: []
related: []
supersedes: []
discovered_from: dot-6el.14
labels: []
created: 2026-12-13
closed: 2026-12-13
close_reason: "Merged in pull request 64 (owner approved, dot-q-301abe66510d35f6). Link check 0 missing on the merged tree; gate passes."
---

Research: builds/dot-6el.14/report.md in the main checkout (255 items: 84 done, 82 superseded, 89 open). Owner answer dot-q-1a80426891f8b232 (2026-12-13): "they can all go". No item becomes a ticket.

## Change
- Remove every plan, roadmap and todo item the report lists from `docs/` and the README: `docs/ROADMAP.md`, `docs/ghostty-integration-plan.md`, the plan sections of `docs/README.md` and `docs/post_install.md`, and the roadmap or "next steps" sections of the root README. Delete a file when nothing but plan text remains; otherwise remove the section and keep the reference content.
- The key reference stops advertising keys that are not wired (the report's E15 to E17 test-runner keys in KEYBINDINGS.md).
- Not here: `docs/sessions/` (archived by dot-6el.13), `docs/specs/` and `docs/briefs/` (records, not plans), tickets.
- Fix every link that pointed at removed text.

## Acceptance
- [ ] Each source file in the report's source key is either gone or has no plan, roadmap or todo section left; list what was deleted and what was kept, per file.
- [ ] Every relative link in README, AGENTS.md, installer/README.md and docs/ resolves (script the check as dot-6el.13 did, show output).
- [ ] `task dot:leaks` and `task ci:run` pass.
