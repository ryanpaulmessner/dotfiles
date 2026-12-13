---
id: dot-vi4.1
title: "What does the tickets/ format and the offline foreman CLI guarantee today?"
type: decision
status: closed
priority: 2
parent: dot-vi4
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: ["wayfinder:research"]
created: 2026-12-13
closed: 2026-12-13
close_reason: "contract is small and recoverable: 14 required keys, one canonical write form, 943 tickets in seven repos; about twenty quirks to decide deliberately"
---

## Question

Write down the contract a replacement must honour: every frontmatter field and its allowed values, the id and child-id scheme, body conventions (Question, Acceptance, Notes), what check validates, how ready and tree are computed, what doc path and foreman.toml add, and the git hooks. Then measure real use across the seven registered repos: ticket counts, which fields and types are actually used, dependency depth and fan-out, largest epics.

## Notes
- 2026-12-13 user: 2026-12-12 research: report at builds/dot-vi4.1/report.md. No write verb was run; write behaviour is from source. A ticket is tickets/<id>.md with 14 required frontmatter keys (plus optional supersedes, kind, parked, parked_reason) and an opaque body; the CLI writes one canonical form (fixed key order, JSON-quoted strings, compact sorted lists) and 846 of 943 real files already match it byte for byte. Measured across seven repos: 943 tickets, 1.88 MB, 374 blocked_by edges, longest chain 7, largest parent 33 children, largest file 80 KB. Decisions a rewrite must make: the hold status (spec says on_hold, code says parked, nobody uses it); bytewise id sort puts .10 before .2; ticket dates are UTC but note paths are local; one malformed file fails every verb except check; lock and I/O failures exit 0; ready ignores the parent; closed tickets may lack a reason (188 do); ids do not define hierarchy (144 parented tickets have dotless ids); child numbers are reused; Notes handling is naive. Every git hook calls the literal command 'foreman check'. The report also lists doc path, the foreman.toml keys used offline, and the write-lock protocol.
