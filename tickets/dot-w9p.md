---
id: dot-w9p
title: "pspg (psql pager in psqlrc) is not installed on Omarchy"
type: task
status: closed
priority: 3
parent: null
blocked_by: []
related: []
supersedes: []
discovered_from: dot-om7
labels: []
created: 2026-11-21
closed: 2026-12-13
close_reason: "psqlrc sets pspg as pager only when installed; checked against an isolated PostgreSQL (PR for fix/backlog-small)"
---

pspg is AUR-only on Arch; taskfiles/pacman.yml does not install it, so the pager psqlrc sets is missing there. Either add an AUR install step (needs a terminal for sudo; unverified) or guard the PAGER line.
