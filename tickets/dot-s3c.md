---
id: dot-s3c
title: "Claude hook refuses agent commands that act as the docket owner"
type: feature
status: closed
priority: 1
parent: null
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-13
closed: 2026-12-13
close_reason: "Claude shell hook refuses agent owner actions on the configured docket repos (owner flag on any verb, direct writes to the approval stores, window decisions); scratch repos pass; tests through the hook."
---

Owner decision 2026-12-13 (docket question docket-q-05daa6d7841d9180, option A; research in docket pull request 76, notes/2026-12-13-research-owner-identity.md there). Docket takes the owner flag on the caller's word and agents run as the owner's user. Guard against the realistic failure: an agent acting as owner by mistake or under a bad instruction.

## Acceptance
- [ ] The Claude command hook refuses an agent shell command that runs docket with the owner flag (answer, go, build limit, triage, migrate, clean-go, and any later owner verb: match the flag, not a verb list), in any spelling the shell allows that the hook can see (env wrappers, absolute path, cargo run, subshells, aliases named in the research note).
- [ ] It refuses writes to the approval stores directly: the go, build-limit and migrated folders under a git folder's docket directory, and edits that set a question's answer fields.
- [ ] It refuses driving the owner's docket window to make a decision (the remote commands the research note lists).
- [ ] Refusal text says what to do instead: ask the owner through a docket question.
- [ ] Tests through the real hook entry point for each case and for the ordinary commands that must still pass (docket without the flag, reads of the stores, scratch XDG dirs used by build tests: decide and state how fixture repos in temp folders are told apart from real ones).
- [ ] AGENTS.md hook notes say plainly that this deters mistakes and is not proof.
