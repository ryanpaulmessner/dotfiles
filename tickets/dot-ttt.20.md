---
id: dot-ttt.20
title: "Collect every game save before any game drive is erased"
type: task
status: closed
priority: 2
parent: dot-ttt
blocked_by: ["dot-ttt.21"]
related: []
supersedes: []
discovered_from: null
labels: ["wayfinder:task"]
created: 2026-11-22
closed: 2026-11-22
close_reason: "All found saves copied, verified and signed off by the user"
---

## Question

Games are re-downloaded, so saves are the only game data that must survive. Save locations found read-only on 2026-11-22 and already checksummed: the Windows profile (Saved Games, the OneDrive Documents folder with per-game folders and My Games, AppData Roaming, LocalLow and Local minus caches), the Steam userdata folder (about 0.7G, 65 app folders), the Ubisoft launcher savegames folder, an older Documents folder on the 1TB SATA SSD with more per-game folders (including FFXIV settings), and ten save folders inside Steam install directories. Copy these into the home directory as one saves archive, verify against the manifests, and get the user's sign-off on the list of games covered before any game drive is reformatted. Game Pass saves: no local save containers were found. Restoring a save into a Linux prefix happens per game when it is reinstalled.

## Notes
- 2026-11-22 user: User (board card, 2026-11-22): also copy the 11 Steam games played since April 2026 (511G) plus Diablo IV, Warcraft III and Guild Wars 2 (the recently used copies, 276G). Everything else is re-downloaded. Copies are unproven; a rejected copy is re-downloaded.
- 2026-11-22 user: Done 2026-11-22: every save location found was copied to ~/Archive/windows and verified against its manifest with zero mismatches; the user signed off the list of games on a board card ('Complete enough'). Steam-Cloud-only games have no local saves to copy.
