---
id: dot-lb3
title: "macOS: the Rust install task fails with 'no latest version found'"
type: bug
status: closed
priority: 3
parent: null
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-14
closed: 2026-12-14
close_reason: "Merged in pull request 83 (owner approved at head 6a84401, dot-q-2e8fadc2a3452fc2). task ci:run passes. Not verified on macOS: the owner runs task rust:install on the Mac once the fork has this commit."
---

## Why
On 2026-12-15 on the owner's Mac, asdf could not resolve the latest Rust version: the command 'asdf install rust latest' stopped with 'error installing version: no latest version found'. Installing a named version (1.100.1) worked. taskfiles/rust.yml runs the same latest form for install and for the user-level pin, so a fresh macOS setup would fail the same way. The cause was not investigated on the Mac (a stale plugin list is one guess). It surfaced because docket now requires Rust 1.100 and the Mac had 1.97.1.

## Acceptance
- [ ] The macOS Rust task installs a Rust that satisfies docket's minimum without relying on asdf resolving 'latest' (for example a pinned version, or updating the plugin first and failing with a clear message)
- [ ] The cause of the failed lookup is reproduced or explained
- [ ] task ci:run passes

## Notes
Cannot be verified on the Omarchy machine, which uses mise; needs the Mac or a macOS runner.
- 2026-12-14 docket: Backlog: Created without an approved epic
