---
id: dot-om7.4
title: "Use mise for .tool-versions on Omarchy"
type: feature
status: closed
priority: 2
parent: dot-om7
blocked_by: ["dot-om7.1"]
related: []
supersedes: []
discovered_from: null
labels: ["omarchy"]
created: 2026-11-21
closed: 2026-11-22
close_reason: "task mise:sync installs all .tool-versions tools (uv first, yamllint needs it); asdf tasks skipped; task ci:run passes on Omarchy"
---

Omarchy ships mise, which reads .tool-versions. On Omarchy skip the asdf install/sync tasks and run `mise install` instead; config/zsh/asdf.zsh must not error when asdf is absent, and zsh needs mise activation. Probe first: whether mise resolves every entry (notably `neovim nightly`) or Omarchy's packaged nvim should be used here.

Check: lefthook, gitleaks, dprint, shellcheck, typos, yamllint, stylua, shfmt resolve in a new zsh; `task ci:run` passes on Omarchy.
