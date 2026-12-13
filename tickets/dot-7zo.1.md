---
id: dot-7zo.1
title: "How do the Herdr app, herdr-core and the terminal herdr relate, and which files configure each?"
type: decision
status: closed
priority: 2
parent: dot-7zo
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: ["wayfinder:research"]
created: 2026-12-13
closed: 2026-12-13
close_reason: "two separate products; the app family is what runs here; track settings, keys, AGENTS.local.md, programs.json and own layouts/mods, plus herdr-core config and templates"
---

## Question

Do herdr-app/hc and the pacman herdr 0.9.5 share one server and session, as the user observed? Which files under ~/.config/herdr-app, ~/.config/herdr-core and ~/.config/herdr are user-owned and safe to track in dotfiles, and which does Herdr rewrite? How is each installed and updated on Arch? What do 'herdr integration install claude|pi|codex', 'herdr --skill', hc templates and AGENTS.local.md put in agent context?

## Notes
- 2026-12-12 research: report at builds/dot-7zo.1/report.md. herdr-app + herdr-core/hc (0.1.21 / 0.1.23, curl install today) and the pacman herdr 0.9.5 multiplexer share nothing at run time. Shell history shows `herdr-app` was typed in Ghostty, so both launches were the app reconnecting to the same herdr-core terminal. Track: ~/.config/herdr-app/{settings.json,keys.json,AGENTS.local.md,programs.json} and own layouts/mods/themes; ~/.config/herdr-core/{config.toml,templates/}; ~/.config/herdr/config.toml. Everything else is rewritten or state; an allow-list .gitignore under a directory symlink is suggested (untested). Omarchy's repo packages herdr-app 0.1.20 and herdr-core 0.1.23; the app self-updates by default. `herdr integration` and `herdr --skill` serve the multiplexer only; app side uses hc --skill, herdr-app --skill, templates and hc notes. Claude Code already reports status to hc. Surprises: systemd lingering got enabled at install time; app telemetry is on by default; an antigravity-cli multiplexer hook is installed.
