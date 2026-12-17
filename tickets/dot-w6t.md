---
id: dot-w6t
title: "devserve: add the GW2 app to the managed app list"
type: task
status: closed
priority: 2
parent: null
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-13
closed: 2026-12-13
close_reason: "GW2 entry added, identical to the stanza proven in skills sk-9ro.7; ports 4130 to 4139 do not overlap we_go_next; file parses."
---

Requested by the skills coordinator for skills ticket sk-9ro.7 (owner Go there). Proven there with a scratch copy of the installed config: up on 4130, pages 200, clean teardown, port overlap with we_go_next refused.

Works only once GW2 pull request 1 (dev config honours DATABASE_URL) is merged; until then the entry is inert.

## Acceptance
- [ ] config/devserve/apps.toml has the gw2 entry with ports 4130 to 4139, no overlap with we_go_next.
- [ ] devserve reads the file without error.
