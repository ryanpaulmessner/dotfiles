---
id: dot-7zo.14
title: "Omarchy package task installs Herdr"
type: task
status: closed
priority: 2
parent: dot-7zo
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-13
closed: 2026-12-13
close_reason: "Omarchy package task installs herdr-app and herdr-core only when Herdr is absent; gate passes; this machine's Herdr untouched; merged as dotfiles PR #3. Fresh-machine install not tested."
---

## What to build

Spec: `docs/specs/herdr-workspace.md`, decision 7. The Omarchy package list names `herdr-app` and `herdr-core`; no other platform's list does. On a machine where `herdr-app` is already installed some other way, the task leaves it alone. The curl installer is not used.

Ask first: replacing this machine's running curl-installed Herdr, or anything that stops or restarts herdr-core.

## Acceptance

- [ ] The Omarchy package list names both packages and no other platform's list does.
- [ ] Running the package task on this machine leaves Herdr untouched: same `herdr-app --version` before and after, and herdr-core was not restarted.
- [ ] `task ci:run` passes.
