---
id: dot-ttt.2
title: "Is Windows removed entirely, and when?"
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
close_reason: "Windows stays bootable until every other drive is done, then is removed"
---

## Question

Does any Windows install stay bootable as a fallback during the migration, or after it? When does the Windows system drive get reformatted, and what happens to the Windows boot entry, which is still first in the boot order?

Evidence: `~/Documents/omarchy-migration/inventory.md`.

## Notes
- 2026-11-22 user: Answer (user, board card, 2026-11-22): keep Windows bootable until the end, then remove. The Windows system drive is the last one converted; its free space is not native working space until then.
