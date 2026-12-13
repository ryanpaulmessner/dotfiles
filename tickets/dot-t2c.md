---
id: dot-t2c
title: "TPM path mismatch between taskfiles/tmux.yml and tmux.conf"
type: bug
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

taskfiles/tmux.yml uses ~/.local/share/tmux/plugins/tpm; tmux.conf clones and runs ~/.tmux/plugins/tpm. task tmux:plugins:manager:install therefore clones a second, unused TPM copy.
