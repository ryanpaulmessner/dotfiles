---
id: dot-o0t
title: "Stop hook: a coordinator turn that ends in a question for the owner must have recorded it in docket"
type: feature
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
close_reason: "Registered as a Stop hook in Claude user settings on the owner's pick (dot-q-814be57e2e64bdc3) and checked in a scratch coordinator-labelled Claude session: one reminder, then the session went to file the question; no second reminder."
---

Requested by the skills coordinator 2026-12-13 after the owner found four asks left in chat (lesson sk-nda.6 there). This coordinator did the same today: after a declined command it asked in chat four times before filing a docket question.

## Acceptance
- [ ] A Claude Code Stop hook, for coordinator sessions only (decide how a coordinator is recognised: the role=coordinator label, or a session in a configured repo's main checkout), reads the final assistant message; if it ends in a question addressed to the owner and the turn neither ran 'docket question new' (or the owner-step verb once docket has one, docket ticket docket-ghb) nor cites an open question or step id, it reminds the agent to record the ask and continue.
- [ ] It reminds; it does not loop forever (one reminder per turn) and never fires for build sessions or ordinary chats.
- [ ] Planted case from the request: final line 'Create the link ~/.local/bin/coordinator-start pointing at the merged script?' with no docket question in the turn triggers it; the same line with a question id cited does not.
- [ ] Tests through the hook entry point; AGENTS.md hook notes updated.

## Notes
- 2026-12-13 user: Hook script and tests merged path: agents/claude-hooks/recorded-asks.py. Still open: registration in Claude user settings (owner decision) and a check against a real Stop event.
