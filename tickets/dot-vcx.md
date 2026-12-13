---
id: dot-vcx
title: "Remove or wire committed.toml (commit-msg hook uses cog)"
type: chore
status: closed
priority: 4
parent: null
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-10-16
closed: 2026-12-13
close_reason: "committed.toml removed; nothing referenced it and cog verify still runs (PR for fix/backlog-small)"
---

lefthook commit-msg runs cog verify; committed.toml is unused config left from upstream.
