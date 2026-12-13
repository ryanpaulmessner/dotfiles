---
id: dot-7zo.8
title: "Which Herdr files does dotfiles track, and how does a fresh Omarchy machine get Herdr?"
type: decision
status: closed
priority: 2
parent: dot-7zo
blocked_by: ["dot-7zo.1"]
related: []
supersedes: []
discovered_from: null
labels: ["wayfinder:grilling"]
created: 2026-12-13
closed: 2026-12-13
close_reason: "track the short user-owned file list; install from Omarchy packages; telemetry off, Omarchy theme on"
---

## Question

Decide the tracked set, the symlink or copy mechanism given Herdr rewrites some files, the install task, and which agent integrations are installed by default.

## Notes
- 2026-12-13 user: 2026-12-12 user accepted the recommendation: track ~/.config/herdr-app/{settings.json,keys.json,AGENTS.local.md,programs.json} and own layouts and mods, plus ~/.config/herdr-core/{config.toml,templates/}; a fresh machine installs Omarchy's herdr-app and herdr-core packages rather than the curl script (updater behaviour with the package untested). Small switches done the same day: telemetry false in settings.json, omarchy-theme-set-herdr-app --activate (themes/omarchy.json published), the old multiplexer's antigravity-cli hook uninstalled; the pacman herdr stays installed unused; system Postgres left running.
