---
id: dot-vi4.7
title: "What is the data model: fields, statuses, types and dependency kinds?"
type: decision
status: closed
priority: 2
parent: dot-vi4
blocked_by: ["dot-vi4.1","dot-vi4.4","dot-vi4.6"]
related: []
supersedes: []
discovered_from: null
labels: ["wayfinder:grilling"]
created: 2026-12-13
closed: 2026-12-13
close_reason: "current format kept, one optional stage field added, listed quirks fixed"
---

## Question

Decide what stays from the current format, what is added (stage, estimates, ordering) and what is dropped, with a glossary.

## Notes
- 2026-12-13 user: 2026-12-12 user: accepted the recommendation. Keep the current ticket files unchanged with no migration; add one optional stage field; fix the quirks: natural id order, local dates, ready respects a closed parent, failed writes exit non-zero, drop the unused hold status. Build state is never written into ticket files.
