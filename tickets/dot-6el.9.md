---
id: dot-6el.9
title: "Omarchy: stop linking whole config folders that tools write into; drop the herdr multiplexer copy"
type: task
status: closed
priority: 2
parent: dot-6el
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-13
closed: 2026-12-14
close_reason: "Merged in pull request 59; follow-ups in 70. Owner ran task dot:migrate-links on the Omarchy machine on 2026-12-14 with Herdr open (step dot-s-14571fc4920c1831): a second run reports 'Everything matches; nothing to do', scripts/config-files.sh check exits 0, Herdr app and core still answer, zsh starts cleanly."
---

Research: builds/dot-6el.4/report.md in the main checkout (O = /usr/share/omarchy, C = repo config, D = taskfiles/dotfiles.yml). Owner pick dot-q-11d86df6132e63f2 (2026-12-13). Picks 1 and 3.

## Change
- herdr multiplexer (the pacman package, not the Herdr app): remove config/herdr/config.toml from the repo's Omarchy replacement list and skip it there; its parsed settings equal Omarchy's stock file. Keep the file only if macOS still links it; say which.
- Herdr app: manage keys.json (and the other tracked files) as individually linked files inside a real ~/.config/herdr-app directory, not a linked directory, so app state and Omarchy's refresh scripts never write into the checkout. Leave herdr-core unlinked until it has config to share.
- Ghostty and tmux: the same question. Either link files individually or keep the directory link and show that Omarchy's refresh commands (omarchy-refresh-config and the tmux and herdr ones) cannot write into the checkout. Choose per tool and justify.
- .gitignore entries that exist only to hide state written through a link go when the link goes.

## Acceptance
- [ ] The link task's plan for Omarchy, shown without running it (add a dry-run or list mode if none exists), lists the new file-level links and no longer replaces herdr.
- [ ] A migration note for the owner: exact steps to move the live machine from today's layout to the new one, with the app closed, as an owner step. The build does not touch ~/.config.
- [ ] task doctor's link checks match the new layout. task ci:run passes.
- [ ] AGENTS.md Herdr and Omarchy sections updated. This replaces the linking part of dot-7zo.13: say what remains of that ticket.

## Notes
- 2026-12-13 user: 2026-12-13 owner in chat: will not close the Herdr app; remove the unused herdr multiplexer config instead ('if you wanna delete one delete the other one'). Build told to remove config/herdr on both platforms and to migrate the app's files without closing it.
