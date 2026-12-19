---
id: dot-wzh
title: "Install Pi's packages from a pinned list in dotfiles"
type: task
status: closed
priority: 3
parent: null
blocked_by: []
related: ["dot-9zk"]
supersedes: []
discovered_from: null
labels: []
created: 2026-12-19
closed: 2026-12-19
close_reason: "Merged in PR 128: Pi settings fragment owns packages (house-guard only), defaultTools (adds grep, find, ls) and skills (hides Omarchy and superwhisper); doctor notes unloaded npm installs. Owner runs task pi:settings (step filed)."
stage: "end"
---

## For you
Installing or syncing dotfiles installs Pi's packages at pinned versions, and `task doctor` says when this machine differs. Pi then behaves the same on every machine.
## Why now
Skills map sk-52z, "Chart a map for the Pi harness setup, aimed at build speed" (linked to map sk-0kq), asked dotfiles on 2026-12-19 to file this side. **Waits on sk-52z's destination: no package changes before then.**

The packages in `~/.pi/agent/settings.json` today:
- the skills checkout's `pi/house-guard`
- `npm:pi-subagents@0.69.0`
- `npm:pi-jev@0.7.0`
- `npm:@bismawy/pi-jev-eye@0.2.1`
- `npm:pi-jev-compaction@1.0.0`
- `npm:pi-jev-lens@0.5.2`
- `npm:@each1024/pi-jev-route@1.0.6`

`pi-web-search` is installed in npm but not listed. It was removed from the list on 2026-12-13 (dot-7zo.6), when it stopped Pi from starting.
## Touches
To be set by the map. Likely shape:
- A pinned package list in dotfiles.
- A `task` step that installs it, run from `install` and `sync`.
- A doctor check for missing, extra or mismatched versions.
- A decision on the stray `pi-web-search` install.
## Leaves alone
The settings file's other keys (separate ticket) and the skills repo's `house-guard` code.
## How to check
To be set with the map. At minimum: on a fresh home, the task installs exactly the pinned list, and `task doctor` flags a changed version.
## Risk or cost
A broken package can stop Pi from starting, as `pi-web-search` once did. Installs need a check that Pi still starts.
## Visual change
No

## Notes
- 2026-12-19 docket: Backlog: Created without an approved epic
- 2026-12-19 user: 2026-12-19: skills map sk-52z's destination is set (owner answer sk-q-29490b1c04068cf4): an approved spec for the Pi build-session setup (extensions, packages, starting context, compaction, routing), with a measured before and after on build speed. Everything installed except house-guard is a removal candidate. Still waiting: the pinned list must come from that approved spec, not from today's install. Don't build before the spec is approved.
- 2026-12-19 user: 2026-12-19T12:25:52-05:00 coordinator: released the sk-52z hold because owner question dot-q-694905898d1afe23 (jev-eye) is now the open ask on this ticket. Still needs sk-52z's approved spec before building; re-hold on sk-52z after the question is answered if the spec isn't approved yet.
- 2026-12-19 user: 2026-12-19T12:29:27-05:00 coordinator: sk-52z closed (owner accept sk-q-4d96fd7febb313e5) without a package spec; this ticket carries on alone. Scope now from skills sk-52z.6 (owner request, Go, held on this ticket): remove pi-subagents, pi-jev, pi-jev-compaction and pi-jev-route; keep Omarchy skills out of builds; end state: no 'Extension issues' block or 'Warning:' line on interactive or dispatch starts. Open owner decisions: jev-eye (dot-q-843e8ee3a871f1c1, after 'narrow' proved impossible: its regex gate has no quoted-text exemption) and pi-jev-lens (question filed). Tell skills t2j7 at merge so sk-52z.6 can run its check.
- 2026-12-19 user: 2026-12-19T12:30:43-05:00 owner answer dot-q-843e8ee3a871f1c1: remove pi-jev-eye with the other sk-52z.6 packages. Still open: pi-jev-lens (dot-q-772477d732f9bd96).
- 2026-12-19 user: 2026-12-19T12:30:53-05:00 owner answer dot-q-772477d732f9bd96: remove pi-jev-lens and add grep, find and ls through defaultTools.
- 2026-12-19 user: 2026-12-19T12:40:14-05:00 skills PR 222 note (notes/2026-12-19-research-pi-community-packages.md): the pi-subagents typebox warning is fixed upstream in 0.90.0, and pi-jev-route is what forced the 0.69.0 pin. No scope change: the owner's sk-52z.6 removes pi-subagents anyway (never called in builds, about 40% of the fixed prompt per sk-52z.2), and both jev questions are answered (remove).
- 2026-12-19 user: 2026-12-19T13:14:12-05:00 owner answer dot-q-b0f49bb6f5746b9c: A, hide Omarchy and superwhisper skills in all Pi sessions via the tracked skills key.
