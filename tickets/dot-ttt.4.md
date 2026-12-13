---
id: dot-ttt.4
title: "How is each copy verified and signed off?"
type: decision
status: closed
priority: 2
parent: dot-ttt
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: ["wayfinder:grilling"]
created: 2026-11-22
closed: 2026-11-22
close_reason: "xxh manifest, re-hash of the copy, OneDrive placeholder check, per-drive user approval"
---

## Question

Which checksum tool and manifest format prove a copy (the system has xxhsum and sha256sum; rsync is installed)? Where do manifests live, how are NTFS-only things handled (junctions, names illegal on Linux, case collisions, alternate streams), and what exactly does the user see and approve before a source is erased?

Evidence: `~/Documents/omarchy-migration/inventory.md`.

## Notes
- 2026-11-22 user: Answer (user, board card, 2026-11-22): good as proposed. Per source drive: xxh checksum manifest of every kept file; copy; re-hash the copy against the manifest; separate check that OneDrive files are real, not online-only placeholders; per-drive summary (file count, bytes, mismatches, errors) approved by the user before anything on the source is erased. Manifests live in ~/Documents/omarchy-migration. From the driver research: copy with links preserved not followed, hard links preserved, every copy-tool error treated as incomplete.
