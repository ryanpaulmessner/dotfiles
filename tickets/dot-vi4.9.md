---
id: dot-vi4.9
title: "What is it called, where does it live, and what commands do agents use?"
type: decision
status: closed
priority: 2
parent: dot-vi4
blocked_by: ["dot-vi4.1","dot-vi4.5"]
related: []
supersedes: []
discovered_from: null
labels: ["wayfinder:grilling"]
created: 2026-12-13
closed: 2026-12-13
close_reason: "docket, own repo, Rust; foreman's ticket verbs kept plus graph and stage; hooks switch to docket check"
---

## Question

Name, repo, core language, and the agent-facing command surface including JSON output.

## Notes
- 2026-12-13 user: 2026-12-12 user: the core language is Rust, not Zig. Reasons given: wants to try it, and hopes Rust's type checker can carry correctness so less formal verification is needed. Concern: agents bypassing checks with any-like escapes. Wants a heavily used Rust skill set to lean on. Language is settled; name, repo and command surface remain open here.
- 2026-12-13 user: 2026-12-12 user accepted: its own repo under ~/dev/utils/ and a short new name unlike foreman. Asked for name options; docket, cairn, trellis and tack are free as commands and Arch package names. Name and agent command surface still open.
- 2026-12-13 user: 2026-12-12 user: the tool is named docket. Still open: the agent-facing command surface.
- 2026-12-13 user: 2026-12-12 user accepted the recommended command surface: docket new, show, ls, ready, update, note, close, reopen, dep, tree, check and doc path keep foreman's verb names; docket graph --json adds layers, node states and unlock counts for the views; docket stage sets the optional stage field; JSON by default when piped; git hooks change from foreman check to docket check at cutover. Repo under ~/dev/utils/, written in Rust.
