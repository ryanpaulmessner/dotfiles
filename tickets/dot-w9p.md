---
id: dot-w9p
title: "pspg (psql pager in psqlrc) is not installed on Omarchy"
type: task
status: open
priority: 3
parent: null
blocked_by: []
related: []
supersedes: []
discovered_from: dot-om7
labels: []
created: 2026-11-21
closed: null
close_reason: null
---

pspg is AUR-only on Arch; taskfiles/pacman.yml does not install it, so the pager psqlrc sets is missing there. Either add an AUR install step (needs a terminal for sudo; unverified) or guard the PAGER line.
