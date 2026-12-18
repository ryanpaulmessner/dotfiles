---
id: dot-hew
title: "Let only the chat session file tickets that start approved from your message"
type: feature
status: closed
priority: 1
parent: null
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-16
closed: 2026-12-16
close_reason: "Merged as pull request 98 at the owner-approved head; base had not moved since the publish gate (180 guard tests, task ci:run). Live guard: ten forms of the owner-request flag refused for this coordinator, an unknown terminal and a session without Herdr (30 of 30); note text, prose body and reads pass. Not verified: a real owner-chat session passing the flag, docket side, pi, macOS."
---

## For you
Only the chat session you type into can file a ticket that starts approved from your quoted message. The shell guard refuses that form for every other agent: coordinators, builds, and any session whose role it cannot confirm.

## Why now
You chose "Your own requests start approved" (docket question docket-q-b7a29bbe65677737) and picked its design in docket ticket docket-79v.2, which is building now. Docket adds one form, `docket new ... --owner-request 'your words'`, and by design does not check who runs it: this guard is the only thing limiting it to the chat session. I probed the live guard on 2026-12-16 and it lets the flag through for anyone today, so this must be live before docket's side merges. The docket coordinator will tell me before that merge.

## Touches
The shell guard in `agents/claude-hooks` and its tests. On a real docket invocation, the flag `--owner-request` (either flag form, any position, and as an argument to any docket command, not only `new`) is allowed only when the session's live Herdr identity is `role=owner-chat` in its own main checkout, using the identity check from dot-wpb. Refused for coordinators, the global coordinator, builds, unlabelled sessions, sessions outside Herdr, conflicting or unknown identity. Refusal text tells the agent to file the ticket normally. The flag inside quoted message text stays data. A line in the `AGENTS.md` shell hook section.

## Leaves alone
Docket's side (docket-79v.2). The existing owner flags, owner commands and record protections, which stay refused for every role including the chat session. Ordinary `docket new`. pi sessions are covered only if they run the same shell script; the report says which.

## How to check
Hook tests, red first: the flag is refused for a coordinator, a build, an unlabelled session, a session with no Herdr terminal, a chat session whose working folder is another checkout, and when Herdr does not answer; it passes for a chat-labelled session in its main checkout; `--owner` is still refused for that same chat session; the flag quoted inside a note passes. After merge, replay through the live guard as this coordinator: refused.

## Risk or cost
Medium. If the check is wrong in the permissive direction, any agent could file work that starts approved in your name. The rule fails closed: anything other than a confirmed chat session is refused. The remaining trust is that the chat session quotes you honestly; your checks are the quote shown in docket's window, the 30-second Undo, and your Approve on the pull request.

## Visual change
No

## Notes
- 2026-12-16 docket: Backlog: Deferred by request
- 2026-12-16 user: Build question answered 2026-12-16: a standalone argument that is exactly the flag counts as the flag even when quoted or used as a value (like --owner today); prose and the attached --body='...' form are data. The spec's --body "$proposal" example is allowed for the chat session. For other sessions an expansion among docket arguments is refused only when the command text names owner-request outside single-quoted message values.
