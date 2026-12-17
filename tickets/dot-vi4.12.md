---
id: dot-vi4.12
title: "Which Rust skills and guardrails does the tracker repo adopt?"
type: decision
status: closed
priority: 2
parent: dot-vi4
blocked_by: ["dot-vi4.11"]
related: []
supersedes: []
discovered_from: null
labels: ["wayfinder:grilling"]
created: 2026-12-13
closed: 2026-12-13
close_reason: "adapt leonardomso/rust-skills, adopt the strict lint gate, and guard the lint config with a global commit-hook rule"
---

## Question

Choose the skill set to lean on, the lint and CI gate that blocks type-system bypasses, and what remains for tests or formal verification.

## Notes
- 2026-12-13 user: 2026-12-12 user accepted the recommendation: adapt leonardomso/rust-skills into the house catalog, trimmed; adopt the strict lint table, clippy.toml, cargo-deny config and gate commands from builds/dot-vi4.11/report.md; add a rule to the global commit hooks refusing agent commits that touch the lint config. The hook rule is approved but not yet added; it lands when the repo exists.
