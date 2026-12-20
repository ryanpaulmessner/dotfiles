---
id: dot-27g.2
title: "Guard docket's projects.toml and projects.local.toml like config.toml"
type: task
status: closed
priority: 1
parent: dot-27g
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-19
closed: 2026-12-19
close_reason: "Merged; guard verified by CI"
stage: "end"
---

## For you
Agents can't change which of your projects are personal or prototyping. Those settings decide which pull requests merge without your Approve, so agent shells and edit tools can't write, move, replace or delete docket's projects.toml or projects.local.toml, or their folder, any more than docket's config.toml.

## Why now
docket-bzn makes project type and protected_paths in ~/.config/docket/projects.toml and projects.local.toml owner-only settings that decide merge verdicts. docket-owner.py protects docket/config.toml but matches neither file. The docket coordinator makes docket-bzn depend on this ticket, so typed verdicts can't merge before the protection does (and dot-hfs waits on docket-bzn).

## Touches
agents/claude-hooks/docket-owner.py: every place config.toml is matched (the paths answer's config key and its expected value, the redirect and writer checks, the copy and move source checks, the Edit/Write path check) gains projects.toml and projects.local.toml under the same config home, honouring XDG_CONFIG_HOME. Tests in test_docket_owner.py. If docket guard paths gains keys for them, accept those; otherwise build them from the config home as config.toml is.

## Leaves alone
Reads of the files (cat, docket's own reads), other guards, docket.

## How to check
Tests, red first, for both files under the default config home and an XDG_CONFIG_HOME override: redirect, tee, cp/mv/install/ln onto, mv/rm/trash of the file and of the docket config folder, sed -i, and the Edit/Write tool path are refused; cat, rg and docket's read commands pass. config.toml's existing tests unchanged. ci:hooks and ci:run pass.

## Risk or cost
Medium: a guard. Matching too loosely could refuse unrelated projects.toml files elsewhere; match only the docket config folder.

## Visual change
No

## Notes
Requested by the docket coordinator, 2026-12-19.
- 2026-12-19 docket: Backlog: Created without an approved epic
- 2026-12-19 user: 2026-12-19T16:38:40-05:00 docket coordinator: docket-bzn depends on this. docket-bzn adds keys 'projects' and 'projects_local' to 'docket guard paths --json' (absolute paths resolved like 'config', XDG_CONFIG_HOME included). Accept them when present; until installed, fall back to config's folder plus projects.toml and projects.local.toml.
