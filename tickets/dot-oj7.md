---
id: dot-oj7
title: "AGENTS files point at the renamed tickets skill"
type: chore
status: closed
priority: 3
parent: null
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-13
closed: 2026-12-13
close_reason: "Both AGENTS files now point at the tickets skill. Neither named the old skill path; they name the foreman tool, which is still accurate. No generated tracker block exists in this repo."
---

The house skill foreman was renamed tickets (skills pull request 30, 2026-12-13). Update the pointers in this repo's AGENTS.md and agents/dev-root/AGENTS.md, and whatever writes the generated tracker block, to the new name and path. Reported by the skills coordinator.
