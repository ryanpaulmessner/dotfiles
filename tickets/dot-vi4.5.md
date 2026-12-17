---
id: dot-vi4.5
title: "Is Zig the right language for the core, and what would it be built on?"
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
close_reason: "Zig pinned to 0.17.1 with zero dependencies is sound if the twice-yearly porting pass is accepted; Rust is the fallback"
---

## Question

Check current Zig (version available through mise here is 0.15.2) for this job: frontmatter and YAML parsing options, JSON output, file watching on Linux, startup time against the 0.3 s escript, testing, and packaging on Arch. Compare briefly with Rust and Go on the same points and on long-term maintenance by coding agents.

## Notes
- 2026-12-13 user: 2026-12-12 research: report at builds/dot-vi4.5/report.md. Latest stable Zig is 0.17.1 (Arch extra and mise both carry it); no 1.0 date; each of the last three releases broke I/O, process or build APIs, about twice a year. Measured on Zig 0.15.2, ReleaseSafe: hello-world starts in 0.18 ms; reading and scanning 3,000 ticket files takes 4.2 ms; foreman --help takes 276 ms. Rust and Go would be in the same speed class (inferred, not installed). No YAML library in any language does byte-stable in-place edits, so the frontmatter editor is owned code either way. Recommends Zig pinned to 0.17.1, zero dependencies, an owned frontmatter module, all std I/O behind one file, a golden round-trip corpus; Rust if a porting pass every six months is unacceptable. Not done: nothing compiled against 0.17.1. A daemon is not needed for speed, only for push updates to views.
