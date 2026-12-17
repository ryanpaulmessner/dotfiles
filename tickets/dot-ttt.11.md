---
id: dot-ttt.11
title: "How does Battle.net under Wine adopt existing WoW game data without a full re-download?"
type: decision
status: closed
priority: 2
parent: dot-ttt
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: ["wayfinder:research"]
created: 2026-11-22
closed: 2026-11-22
close_reason: "Whole-folder copy then per-flavor Install/Locate; replace not merge; native drive via drive letter exposed to umu"
---

## Question

The Linux Battle.net prefix has one WoW flavor; the Windows install has seven plus 138G of shared data. Can the shared data and flavor folders be copied into the prefix (or the prefix pointed at a library on another drive) so Battle.net only verifies? What are the known problems with addon folders, settings and combat logs under Wine, and with a library on a separate mount?

Evidence: `~/Documents/omarchy-migration/inventory.md`.

## Notes
- 2026-11-22 user: Answer (research, 2026-11-22; report builds/dot-ttt.11/report.md; nothing tested): yes, a whole-folder copy of the Windows install into the prefix can be adopted per flavor via Install-over-existing or Locate, so Battle.net verifies instead of downloading. Evidence is a Blizzard staff forum reply, user reports and the Warcraft Wiki; Blizzard's support articles were seen as snippets only. Replace the prefix game folder, never merge two Data folders (the Windows Data already includes Forever). A library on another native drive works as a dosdevices drive letter if the mount is exposed to the umu container; running from NTFS in place is not recommended. Do not copy launcher state, shmem, caches or Config.wtf. No sourced Wine-specific problems for addons, settings or combat logs; inferred risks are case-duplicate AddOns folders after a merge and symlinks in the game folder. Local facts: prefix is umu + GE-Proton; its Forever WTF already holds copied account data.
