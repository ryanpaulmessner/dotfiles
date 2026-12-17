---
id: dot-vi4.4
title: "What does the Open Factory Spec need from a work source?"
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
close_reason: "spec has no work-item format; tracker needs a ready query or events, write-back commands and its own stage field"
---

## Question

Read the parts not yet read: the JSON Schemas in schemas/, docs/factory.md, docs/workers.md, the warp-factory-examples repo and the Warp Factories docs. How does work arrive at a factory (triggers, webhooks, automations), what fields describe a unit of work, and what would a local tracker have to emit or accept to hand a ticket to a factory and record its stage?

## Notes
- 2026-12-13 user: 2026-12-12 research: report at builds/dot-vi4.4/report.md. The spec is a file format only. Work enters through automation triggers (provider, event, free-form filter, or a cron schedule) and webhooks; provider and event names are runtime-defined, so a local tracker can be its own provider. Stage inputs and outputs are prose; the spec has no ticket id, branch, status or stage-position field and says nothing about how gates are answered. Warp's runtime holds those (ticket_ref as source:id, blueprint_stage, an inbox). No local runtime exists; Warp self-hosting needs its control plane and an Enterprise plan. Warp's examples use its own v1alpha1 schema, which is not interchangeable with spec 0.1 and has no x- extension allowance. A tracker needs: a ready query or event surface, read/note/status/close commands, and its own stage field (factory, stage path, open gate, run id).
