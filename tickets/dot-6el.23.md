---
id: dot-6el.23
title: "Link migration leaves old runtime files in the checkout, failing the spelling check"
type: bug
status: closed
priority: 1
parent: dot-6el
blocked_by: []
related: ["dot-6el.9"]
supersedes: []
discovered_from: null
labels: []
created: 2026-12-13
closed: 2026-12-13
close_reason: "Merged in pull request 70 (owner approved, dot-q-bb6d6f1a51a9a274). task ci:run now passes in the main checkout and on a clean checkout. The live migration run is tracked on dot-6el.9."
---

Pull request 59 (dot-6el.9) removed the nested ignore files under config/. In the main checkout the old folder links left untracked runtime state behind: config/tmux/plugins (tmux plugin checkouts) and editor helper files in config/herdr-app/mods/copy and leader. typos now reads the plugin sources and reports 41 findings, so task ci:run and the commit hook fail in the main checkout. task dot:migrate-links copies this state to the real folders but leaves the originals in the checkout.

## Acceptance

- After task dot:migrate-links, leftover untracked files from the old links are moved out of the checkout into the printed backup folder (never tracked files, never anything the migration did not create a copy of first), and the run says what it moved.
- A rerun after an earlier migration also moves them.
- Before the owner has migrated, task ci:run in a checkout with such leftovers does not fail on them, or fails with one line telling the owner to run the migration.
- task ci:run passes in the main checkout afterwards; scratch-HOME tests cover both cases.
