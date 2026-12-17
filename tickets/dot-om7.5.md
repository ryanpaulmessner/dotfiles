---
id: dot-om7.5
title: "zsh + zinit as the login shell on Omarchy"
type: feature
status: closed
priority: 2
parent: dot-om7
blocked_by: ["dot-om7.2","dot-om7.3","dot-om7.4"]
related: []
supersedes: []
discovered_from: null
labels: ["omarchy"]
created: 2026-11-21
closed: 2026-11-22
close_reason: "zsh is the login shell; zsh -lic 'echo ok' prints only ok; omarchy CLI, mise tools, pi wrapper and wl-copy alias work in zsh"
---

Install zsh, set it as the login shell, install zinit. zshenv/zshrc must load Omarchy's environment (OMARCHY_PATH + PATH, which ~/.bashrc gets from /usr/share/omarchy/default/bash/env-bootstrap) so `omarchy` commands keep working. Guard the brew aliases and the xclip pbcopy alias; add a wl-copy equivalent. ~/.p10k.zsh and the *.local files are untracked: copy them from the WSL disk or regenerate (user's call).

Check: `zsh -ic 'echo ok'` prints only ok; `omarchy version` works from zsh; Tab completion and vi-mode work; `git config --get user.email` resolves.
