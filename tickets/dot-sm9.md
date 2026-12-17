---
id: dot-sm9
title: "Owner guard refuses edits to source files under a folder named questions"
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
close_reason: "The guard treats only a checkout's own top-level questions folder as records; source folders named questions pass; tests through the hook."
---

2026-12-13: the owner guard refused a build's edit of crates/docket-window/src/questions/cards.rs. It treats any path containing /questions/ as a question record. Only the questions folder at the top of a checkout holds records.

## Acceptance
- [ ] A write to <checkout top>/questions/... in a configured repo is still refused; a write to any deeper folder named questions is not treated as a record.
- [ ] When the checkout top cannot be determined, keep the old, wider rule.
- [ ] Tests through the hook.
