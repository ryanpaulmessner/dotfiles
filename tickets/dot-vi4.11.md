---
id: dot-vi4.11
title: "Which widely used Rust skill sets and lint guardrails keep agent-written Rust honest?"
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
close_reason: "no heavily used Rust skill set exists; adapt leonardomso/rust-skills and let a strict lint gate plus a differential test do the enforcing"
---

## Question

The user chose Rust for the core and wants to lean on its type checker for correctness, with agents prevented from escaping it. Find (1) the most heavily used agent skill sets and AGENTS.md conventions for Rust, with adoption numbers, licences and maintenance state, and how each would enter the house catalog in ~/dev/utils/skills; (2) the Rust equivalents of TypeScript's any and other bypasses (unsafe, unwrap/expect/panic, as casts, dyn Any, allow attributes, indexing, transmute, lossy conversions, stringly typed data) and the compiler, clippy and cargo settings that forbid each mechanically; (3) which correctness properties of this tool the type system can carry (parse-don't-validate ids and statuses, typestate, exhaustive matches) and which still need tests (byte-stable round trips, graph logic).

## Notes
- 2026-12-13 user: 2026-12-12 research: report at builds/dot-vi4.11/report.md. Nothing was compiled (Rust is not installed); lint names were checked against clippy 0.1.100 source and the stable rustc listing. No Rust agent skill set is heavily used: the largest have 8.6K to 26K installs. Recommended primary source: leonardomso/rust-skills (MIT, 834 stars, one maintainer, examples compile-checked in CI), taken in mode adapt and trimmed; the house catalog is at about 2473 of 2500 always-on tokens. Microsoft's Pragmatic Rust Guidelines and the uv AGENTS.md are the best references. The report gives a full Cargo.toml lints table, clippy.toml, cargo-deny config, gate commands, a tested lint-floor script and a text-check list. Every listed bypass has a mechanical guard except '_ = expr;', matches!/if let hiding variants, and clone-to-appease-the-borrow-checker. Config weakening needs a guard outside the repo: a commit hook refusing agent commits that touch protected paths; pi's house-guard only sees bash calls. Types can carry ids, dates, closed enums, raw versus validated tickets and resolved graph references; they cannot carry byte-stable round trips, ready semantics or CLI behaviour. Strongest test: differential run against the existing foreman over the 943 real tickets, plus proptest, insta and cargo-mutants.
