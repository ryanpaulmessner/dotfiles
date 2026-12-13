---
id: dot-vi4.13
title: "What is the fixed document structure, and how are documents tied to tickets?"
type: decision
status: closed
priority: 2
parent: dot-vi4
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: ["wayfinder:grilling"]
created: 2026-12-13
closed: 2026-12-13
close_reason: "existing builds/, notes/, docs/specs and docs/adr layout, owned and enforced by docket and shown on the task page"
---

## Question

The user wants agents funnelled into one prescribed directory structure and wants to see each ticket with its documents. Decide the allowed document kinds and paths, whether the tool creates the paths and refuses others (as foreman doc path and its layout check do today), how a document links to its ticket, and what the per-ticket view shows. Inputs: the doc path and layout sections of builds/dot-vi4.1/report.md.

## Notes
- 2026-12-13 user: 2026-12-12 user: accepted the recommendation. Keep the layout foreman enforces and make docket own it: builds/<ticket>/ for brief, report, review, plan and PR text; notes/<date>-<kind>-<slug>.md; docs/specs/; docs/adr/. The tool hands out paths, the commit check refuses any other new document, and the task page lists everything under that ticket's folder.
