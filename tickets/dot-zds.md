---
id: dot-zds
title: "Backup guide: say which private setting is wrong instead of 'unsafe-home-config'"
type: bug
status: closed
priority: 2
parent: null
blocked_by: []
related: ["dot-ttt.32"]
supersedes: []
discovered_from: null
labels: []
created: 2026-12-14
closed: 2026-12-14
close_reason: "Merged in pull request 78 (owner approved, dot-q-c21eac5756925d32). Backup tests and task ci:run pass on a fresh checkout of master. Not verified against the real guide or real restic; the installed nightly copy is unchanged."
---

## Why
On 2026-12-14 the owner's first run of backup/first-run.sh stopped at step 2 with 'Check your settings and mounts: unsafe-home-config.' The cause: password_file in the private config still held the placeholder left for the owner to fill in. The message names neither the setting nor the fix, so the owner could not continue alone.

## Acceptance
- [ ] A placeholder or otherwise unusable unlocked, cipher or password_file setting stops the guide with the setting's name and what a valid value looks like, never the value itself
- [ ] The guide offers a default private location for the password file when the setting is still the placeholder
- [ ] backup tests cover the placeholder case; task ci:run passes

## Notes
- 2026-12-14 docket: Backlog: Created without an approved epic
