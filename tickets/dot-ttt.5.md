---
id: dot-ttt.5
title: "Which WoW clients move to Linux, and where do logs, addons and settings live?"
type: decision
status: closed
priority: 2
parent: dot-ttt
blocked_by: ["dot-ttt.11"]
related: []
supersedes: []
discovered_from: null
labels: ["wayfinder:grilling"]
created: 2026-11-22
closed: 2026-11-22
close_reason: "Retail and Forever move to Linux; all combat logs kept; other versions keep only addons, settings and screenshots"
---

## Question

Which flavors are carried over (retail, the classic variants, Forever, PTR, the private-server client)? Are game data files copied or re-downloaded? Where do the retail combat logs (65G), addon folders, settings and screenshots live, and which of the two Forever installs is authoritative?

Evidence: `~/Documents/omarchy-migration/inventory.md`.

## Notes
- 2026-11-22 user: Answer (user, board cards, 2026-11-22): carry over Retail and Forever only (user note: the others are not really played any more). Keep all 65G of retail combat logs. Per the card text, addons, settings and screenshots of the other versions are still kept as files; their game data is not. Ascension client was not selected. Method per the Battle.net research: whole-folder copy replacing the Linux game folder, then adopt Retail first. Where logs and addons live on disk follows the layout decision.
- 2026-11-22 claude: Revised (user, board card note, 2026-11-22): no WoW or Battle.net game data is copied; Battle.net downloads Retail on Linux. Only user data moves: settings, addons, screenshots and other user files, placed into the Linux Battle.net install. Done the same day: Retail WTF, Interface, Screenshots, Fonts and Logs (29,184 files, 67G, all combat logs) placed in the Linux install's _retail_ folder and verified against the manifest with zero mismatches; the Windows Config.wtf set aside so graphics settings regenerate; Windows Forever screenshots placed (the Linux Forever settings and addons are newer and were left alone); the other versions' settings, addons, screenshots and logs, plus the spare Retail interface and fonts folders, archived under ~/Archive/windows/wow-other and verified. Not yet done: installing Retail from Battle.net and confirming it picks up the placed folders.
- 2026-11-22 user: 2026-11-22: user installed Retail from Battle.net on Linux ('installed enough to play'). Checked by the coordinator: the game binaries now sit beside the placed folders, and all 29,183 placed files still match the Windows manifest (only the set-aside Config.wtf is absent, as intended), so the install did not overwrite settings, addons, screenshots or logs. Not yet observed: a launch. No settings file has changed since placement, so whether the game loads the addons and characters' settings is still unconfirmed.
- 2026-11-22 user: 2026-11-22: user launched Retail on Linux and confirmed in chat that the installed addons and settings looked good. CurseForge was still registered against the old Windows locations (one on the erased small SSD, three on the now read-only 1TB SATA SSD), which caused permission errors; the user re-pointed it at the Linux install and it is resyncing. The WoW gate for erasing the 1TB SATA SSD is passed.
