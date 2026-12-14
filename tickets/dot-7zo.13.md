---
id: dot-7zo.13
title: "Track Herdr's user-owned config in dotfiles"
type: feature
status: closed
priority: 2
parent: dot-7zo
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-13
closed: 2026-12-14
close_reason: "No build needed after the owner's link migration: per-file links replaced the whole-folder links this ticket describes (pull requests 59 and 70), so box 1 no longer applies. Verified 2026-12-14: tracked Herdr files are linked; live proof passed (owner changed a setting in the app: settings.json is still a link and the change shows as a diff to the tracked file, no other Herdr file in git status); telemetry off, theme omarchy; AGENTS.local.md and the AGENTS.md Herdr section exist; task dot:leaks clean; task doctor and the link check pass."
---

## What to build

Spec: `docs/specs/herdr-workspace.md`, decisions 1 to 6, 8 and the dotfiles half of 22. The app's config folder, herdr-core's config folder and the old multiplexer's config folder each become a dotfiles `config/<tool>/` directory, linked like every other tool, with an allow-list ignore file (ignore everything, un-ignore the tracked files). Existing contents move into the dotfiles directory before linking. On Omarchy the three names join the list of directories `dot:symlink` replaces. Create `AGENTS.local.md` with Ryan's standing notes. Add a short Herdr section to the dotfiles `AGENTS.md` (two products, which is primary, tracked files, the app's own manual as the authority). `keys.json` stays untracked until Ryan customizes it.

Ask first: the app must be closed while its folder is swapped. Ryan does the swap or says when; the builder never quits the Herdr app. If the link fails the live proof, stop and ask before trying another mechanism.

## Acceptance

- [ ] After `task dot:symlink`, the three Herdr config folders are links into dotfiles.
- [ ] After quitting and reopening the app and changing a setting in its Settings screen: the links are still links, the change shows as a diff to tracked `settings.json`, and `git status` shows no other Herdr file.
- [ ] Tracked `settings.json` keeps telemetry off and the Omarchy theme following the system theme.
- [ ] `AGENTS.local.md` exists and the dotfiles `AGENTS.md` has the Herdr section.
- [ ] No secret, token or machine path is in any tracked Herdr file (`task dot:leaks` passes).
- [ ] `task ci:run` passes.

## Notes
- 2026-12-13 user: 2026-12-12: keys.json is now customized (ctrl-s bound to the leader mod), so track it. config/herdr-app/mods/leader already lives in dotfiles and is linked into the mods folder by hand; fold that link into the config folder move. Backup keys.json.before-leader can be deleted.
