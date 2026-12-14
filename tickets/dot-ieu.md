---
id: dot-ieu
title: "Shell guard reads quoted message text as a deletion command"
type: bug
status: closed
priority: 3
parent: null
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-13
closed: 2026-12-13
close_reason: "Merged in pull request 71 (owner approved, dot-q-fc6d5b4faa4dd859). Verified live in the coordinator's session: quoted prose mentioning the word ran; a bare deletion inside sh -c was refused; the ten-case probe file gives the expected verdicts against the installed hook."
---

block-dangerous-shell.sh refused an hc send, and later a docket new, whose double-quoted text mentioned git's remove subcommand followed by a path. It reported that a bare deletion command is blocked. Nothing was being deleted: the words were prose for another terminal or a ticket body. Same family as dot-qgq (text read as a command).

## Acceptance

- A command whose only mention of the deletion command is inside a quoted argument to another program (hc send, docket new or note, git commit -m) is allowed.
- The bare deletion command as a command word, including after a separator, a pipe, or inside sh -c, is still refused.
- git's own remove subcommand on a path is allowed or refused deliberately, with a test saying which.
