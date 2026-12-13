---
id: dot-7zo.15
title: "Push hook: a branch name must carry a ticket id in repos that use docket"
type: task
status: open
priority: 2
parent: dot-7zo
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-13
closed: null
close_reason: null
go: {"by":"owner","at":"2026-12-13T21:17:52.977580221Z"}
---

Ryan accepted this in docket question docket-q-e08a7bc3400bafb7 (2026-12-13): pull requests showed no ticket in docket because small branches (docs/..., chore/...) left the id out.

## Acceptance
- [ ] In a repo with docket.toml, pushing a branch whose name lacks an id with that repo's prefix is blocked with a message that shows the expected form
- [ ] pr-assets (pull request images) is exempt; repos without docket.toml are unaffected; an undeterminable repo is allowed
- [ ] Tests cover each case; pi's house-guard runs the same hook
