---
id: dot-7zo
title: "Herdr becomes the agent workspace; foreman factory parked"
type: epic
status: closed
priority: 2
parent: null
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: ["wayfinder:map"]
created: 2026-12-13
closed: 2026-12-14
close_reason: "Owner decision dot-q-40f29f39da756dd5: close as done. Herdr is the agent workspace and foreman is parked; 17 child tickets closed with their own evidence. The later-added work of bringing the remaining foreman repos onto docket continues as the separate Backlog ticket dot-7zo.17 (no longer a child). README: already describes Herdr as the workspace; nothing new for a reader at this close."
---

## For you
Herdr is the agent workspace on this machine and foreman is parked. That part is finished (17 of 18 tickets closed). The one thing left under this epic is bringing the remaining foreman repos onto docket (dot-7zo.17).
## Why now
The epic was moved to Backlog by an automatic sweep while one ticket is still open. Approving it lets that last ticket proceed; closing it instead is offered in question dot-q-40f29f39da756dd5.
## Touches
Only what dot-7zo.17 touches: the ticket setup of the WoW addon repos and foreman, and the docket window's list of repos.
## Leaves alone
Everything already delivered: Herdr config, hooks, skills, the backup and install work. Foreman stays parked, not uninstalled.
## How to check
The moved repos appear in the docket window with their tickets, and `docket check` is valid in each.
## Risk or cost
Large old backlogs can swamp the Board unless triaged first.
## Visual change
No

## Destination

An approved spec (tight-spec format, with design pack) plus build tickets, for making the Herdr app the default agent workspace on Omarchy: Herdr config tracked in dotfiles and installable on a fresh machine, agent context files and skills in ~/dev/utils/skills and ~/dev/dotfiles pointing at Herdr instead of the foreman factory, and tmux-bound tools replaced where Herdr covers them.

## Notes

- Repos: ~/dev/dotfiles (this tracker), ~/dev/utils/skills (house skills), ~/dev/utils/foreman (the parked app).
- Primary surface is the Herdr app (herdr-app + herdr-core/hc). The pacman `herdr` 0.9.5 is a separate, older multiplexer that is not running; herdr.dev docs, `herdr integration` and `herdr --skill` describe it, not the app. App authority: ~/.config/herdr-app/AGENTS.md, `hc --skill`, `herdr-app --skill`.
- Foreman is parked, never uninstalled. User, 2026-12-12: agents must not connect to foreman, post cards to it, or interact with it. Offline ticket verbs are allowed as an interim; service verbs never.
- tmux stays installed and usable from a plain Ghostty window; it need not be integrated with Herdr.
- Omarchy first. No config changes during the map, except the parking task already done.
- Skills to consult: omarchy (any ~/.config edit), writing-for-agents (AGENTS.md and skill edits), foreman (ticket commands).
- Herdr app docs: ~/.config/herdr-app/AGENTS.md, hc --help, herdr --skill, https://herdr.dev/llms.txt.
- 2026-12-14 docket: Backlog: No Go mark or approved epic (park-unmarked)

## Decisions so far

- [How do build sessions run in Herdr: port dispatch, adopt Herdr's method, or drop it?](tickets/dot-7zo.6.md): thin dispatch and orient skills over hc; builds are labelled child terminals in their own spaces; questions in chat; the user pushes
- [Does pi report status to hc, and can one launch be both a child and a visible space?](tickets/dot-7zo.10.md): yes to both; the trust prompt was not reproduced; pi fails to start with its current extensions
- [Which Herdr files does dotfiles track, and how does a fresh Omarchy machine get Herdr?](tickets/dot-7zo.8.md): the short user-owned list; Omarchy packages; telemetry off and Omarchy theme on (done)
- [Which tmux-bound tools are replaced, kept for plain Ghostty, or dropped?](tickets/dot-7zo.7.md): fix the editor variables, delete dead helpers and the coord alias, keep the plugins
- Foreman service instructions stripped on 2026-12-12 (user go-ahead, ahead of the spec): board sections of the foreman skill moved to skills/foreman/references/board-parked.md; cards replaced by chat in flow, to-tickets, tight-spec, design-pack, finishing-a-development-branch, tdd, diagnosing-bugs, verify-before-claiming and lessons; parked banners on dispatch and orient; pi-window no longer registers or dispatches; pi foreman-wait package removed; FOREMAN_TOKEN_FILE export commented out in ~/.zshenv.local. Uncommitted in ~/dev/utils/skills.
- [Do ticket files and the offline foreman CLI stay as the tracker while the factory is parked?](tickets/dot-7zo.5.md): ticket files stay; agents use only the offline ticket verbs for now; a new local tracker is charted as its own map (dot-vi4)
- [How do the Herdr app, herdr-core and the terminal herdr relate, and which files configure each?](tickets/dot-7zo.1.md): two separate products, only the app family runs here; a short allow-list of user-owned files is safe to track; app is a curl install that self-updates, Omarchy also packages it
- [What is Herdr's own way to launch, watch and steer parallel agent builds?](tickets/dot-7zo.2.md): hc parent/child runs replace the tmux scripts; tickets, approvals and push have no Herdr equivalent; recommends thin dispatch and orient skills over hc
- [Where does agent context reach the foreman service, and where only the offline ticket CLI?](tickets/dot-7zo.3.md): AGENTS.md blocks are offline-only; the service lives in five skills, a pi extension, pi-window, one env export and the coord alias
- [Which tmux-bound pieces of dotfiles does Herdr cover?](tickets/dot-7zo.4.md): nothing auto-attaches; only the tmux popup editor variables break; session, search and yank plugins are redundant, hints and copy mode have no Herdr answer
- [Park the foreman factory services](tickets/dot-7zo.9.md): web, worker and tmux services stopped and disabled, nothing uninstalled; one systemctl line restores them

## Not yet specified

- App defaults still to review: auto-update on, systemd lingering enabled at install.
- Whether the still-running system Postgres (it holds the foreman databases) should be stopped too.
- Push, PR and approval flow without the board: who pushes, and where a build-time question is recorded.
- Look and keys of the Herdr app: layout, keys.json against tmux muscle memory, theme following Omarchy, any custom mods. Waits on knowing which files are safe to track. Omarchy ships a Herdr theme sync (omarchy-theme-set-herdr-app) that is not active on this machine.
- What happens to the hand-written ~/.config/herdr/config.toml for the terminal version.
- Whether orient, devserve and flow need changes once the build-session method is chosen.
- macOS and WSL parity.
- What the foreman web board and scheduler did that nothing replaces while parked.

## Out of scope
