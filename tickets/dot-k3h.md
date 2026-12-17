---
id: dot-k3h
title: "zinit cht.sh snippet download has no timeout: first shell start hangs when cht.sh is unreachable"
type: bug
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
close_reason: "cht.sh downloads bounded at 1 s connect and 3 s total and non-fatal; isolated shell start with an unreachable host timed (PR for fix/backlog-small)"
---

Found 2026-11-21 on a fresh Omarchy install: cht.sh was unreachable and the zinitrc cht.sh snippet curl (--retry 2, no timeout) blocked zsh for 5+ minutes. Worked around on that machine by copying the cached snippet from the WSL disk. Machines with the snippet cached are unaffected.
