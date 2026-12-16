---
id: dot-wpb
title: "Give the chat session and the coordinator loop their own turn-end checks"
type: feature
status: closed
priority: 2
parent: null
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-16
closed: 2026-12-16
close_reason: "Merged as pull request 93 (2f8b8cb) at the owner-approved head. Live: the dotfiles coordinator passes a listed command, an unknown terminal ID is refused it and may still write a note, a build terminal passes; the Stop hook skips with a notice for unknown identity. 166 hook tests and task ci:run pass on a fresh checkout. Not verified: a live chat and coordinator pair (skills trial, sk-4wr), pi, macOS."
---

## For you
When each repo has a chat session and a coordinator loop, each one is stopped for its own reason. The coordinator loop is held to stalled Go work. The chat session is held to recording what it asks you, and is never blocked because a build has not finished.

## Why now
You chose the split on 2026-12-15 (skills question sk-q-e3cbe037e7ad771e, skills epic sk-4wr). The turn-end checks live in this repo, and today both decide "is this a coordinator" from the folder, so a chat session in the main checkout would be told to clear stalled work. The skills coordinator asked for this ticket; their side is sk-4wr.3. Design: section 3 of `builds/sk-rep/plan.md` in the skills checkout.

Do not start before skills ticket sk-4wr.2 (start and find the pair) is merged: it fixes the label contract (`role=owner-chat`, `role=coordinator`, session names) this change reads.

## Touches
In `agents/claude-hooks`:

1. `coordinator.py`: identify a session by its live Herdr role label (from `hc get` on `HC_TERMINAL_ID`) plus its main checkout. Never by the folder alone. Reject build and scratch labels first.
2. `stalled-go.py`: applies only to `role=coordinator`. The global coordinator's notices stay separate.
3. `recorded-asks.py`: applies to `role=owner-chat` and stays on the coordinator. The chat session is never blocked for a stalled Go ticket.
4. New refusals before a command runs (the shell guard, `block-dangerous-shell.sh`), in two cases only: the session is `role=owner-chat`, or its identity conflicts or cannot be read. Refused: the coordinator-only commands (launching and closing out builds, steering build terminals, holds, releases, steps, closing tickets, status changes, pushes, and creating, editing or merging pull requests). A chat session can still file tickets, notes and questions, read anything, and message its own coordinator. Sessions with no role label behave as today. The exact list is in the notes.

Tests for each hook, and the Stop hook section of `AGENTS.md`.

## Leaves alone
The owner-record and merge-approval guards: they stay on every role and keep checking targets and the approval pin, not who runs dispatch. The pi house-guard side and the writer-table rules (skills sk-4wr.3). How the pair is started (skills sk-4wr.2). Sessions without Herdr keep today's checkout-only rule.

## How to check
Hook tests: a chat-labelled session with a stalled Go ticket ends its turn unblocked; a coordinator-labelled one is blocked once; a chat session ending on an unrecorded question is reminded; a session with no role label behaves as today; a chat session, or one whose role conflicts or cannot be read, is refused a coordinator-only command with the agreed message and can still file a note. Then live in skills' trial pair: the chat session ends a turn while a Go ticket is stalled.

## Risk or cost
Medium. A wrong role check could silence the stalled-Go reminder for every coordinator on this machine, since the hooks go live when the main checkout syncs. Each Stop and each shell command now depends on `hc get`. If Herdr does not answer for a labelled session, turn-end checks say so and let the turn end, and the coordinator-only commands are refused until it answers, which would pause a real coordinator too.

## Visual change
No

## Notes
- 2026-12-16 docket: Backlog: Deferred by request
- 2026-12-16 user: Scope settled with the skills coordinator (t75) on 2026-12-16 for the trial. (a) No new refusals for an unlabelled session. Pre-command refusals apply only when the session is role=owner-chat, or its identity conflicts (role label present but main checkout does not match, or a second live session holds the same role for that checkout). Coordinator-only list: launch.py prepare/fill/start/round/design; closeout.py publish/retire/records/install (approved is a read, allowed); hc run; hc send, keys, kill, rm aimed at a terminal labelled ticket=<id>; docket hold, release, step create, close, update --status; git push; gh pr create, merge, edit. Chat may run docket new, note, question new, every read, and hc send to the role=coordinator terminal of its own checkout. Refusal text: "coordinator-only: write an instruction note on the ticket instead". At turn end an unlabelled session gets nothing new. (b) HC_TERMINAL_ID unset: keep the checkout-only fallback. HC_TERMINAL_ID set but hc get fails or finds no terminal: unknown identity, no folder fallback; turn-end checks report the gap and allow the stop; the coordinator-only list is refused. Start only after skills sk-4wr.2 merges; t75 will say when and will warn of label contract changes.
- 2026-12-16 user: Build question answered 2026-12-16 by the coordinator: a session whose Herdr labels are readable and carry no role label is neither role and gets no turn-end reminders, even in the main checkout (change from today, per 'never by the folder alone'). HC_TERMINAL_ID unset keeps the checkout-only rule. On hc timeout the listed commands are refused for any session, no hc query for other commands. Duplicate lookup only at Stop and on listed commands; at Stop a conflict reports the gap and allows the stop.
- 2026-12-16 user: 2026-12-16 correction from the skills coordinator before approval: closeout.py regate is coordinator-only (it writes the gate record the merge check trusts); only closeout.py approved is a read. Added in f050c2b.
