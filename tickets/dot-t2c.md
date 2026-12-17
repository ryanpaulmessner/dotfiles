---
id: dot-t2c
title: "TPM path mismatch between taskfiles/tmux.yml and tmux.conf"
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
close_reason: "taskfiles/tmux.yml installs TPM at ~/.tmux/plugins/tpm, the path tmux.conf loads (PR for fix/backlog-small)"
---

taskfiles/tmux.yml uses ~/.local/share/tmux/plugins/tpm; tmux.conf clones and runs ~/.tmux/plugins/tpm. task tmux:plugins:manager:install therefore clones a second, unused TPM copy.
