## Summary

```diff
- The turn-end hooks decided "this is a coordinator" from the folder. A chat session opened in a
- repo's main checkout would be told to clear stalled Go work, and nothing stopped it from
- launching, closing out or merging.
+ Hooks read the session's live Herdr role label and check it against the main checkout.
+ Coordinator loop (role=coordinator): stalled-Go check and recorded-asks check, as today.
+ Chat session (role=owner-chat): recorded-asks check only. Never blocked for a stalled ticket.
+ Chat, or a session whose role conflicts or cannot be read, is refused coordinator-only
+ commands: "coordinator-only: write an instruction note on the ticket instead".
```

This branch contains pull request 92 (short commands in steps for another machine), because both change
the same guard file. Approve and merge 92 first; this one then shows only its own change.

Coordinator-only commands: launching and closing out builds, `hc run`, steering a build terminal, docket
hold, release, step create, close and status changes, `git push`, and creating, editing or merging pull
requests. A chat session can still file tickets, notes and questions, read anything, and message its
coordinator.

Behaviour changes for existing sessions:

- A session Herdr can see, with no role label, gets no turn-end reminders, even in a main checkout. Today
  the folder alone qualifies it. Sessions started outside Herdr keep the folder rule.
- A coordinator whose working folder is not its main checkout, or with a second live coordinator for the
  same checkout, counts as conflicting: turn-end checks are skipped with a notice and coordinator-only
  commands are refused.
- If Herdr does not answer within 2 seconds, coordinator-only commands are refused for every session in
  Herdr, builds included, until it does. Builds do not use those commands in normal work, and can still
  report when the coordinator's terminal is readable.

## Try it

Nothing to run until the skills trial pair exists. Then, in the chat session: ask it to close a ticket. It
should answer that this is the coordinator's job and leave an instruction note instead.

## Evidence

**Before:** both Stop hooks used the folder; no role limit on commands.

**After**, real hooks with a stand-in Herdr and a stalled ticket `demo-1`:

```
stalled-go.py, owner-chat: exit 0, no output
stalled-go.py, coordinator: {"decision": "block", "reason": "Stalled Go tickets:\ndemo-1: Task 1 ..."}
stalled-go.py, failed hc get: exit 0, stderr: Herdr identity unknown; skipping Stop check.
shell guard, owner-chat, docket close demo-1: BLOCKED: coordinator-only: write an instruction note on the ticket instead
```

- Coordinator checks against the real Herdr on this machine: the dotfiles and skills coordinators resolve as
  coordinator, the global coordinator as global, a build terminal as neither. Through the branch's guard:
  `docket close` passes for the real coordinator and for a build terminal, is refused for an unknown terminal
  ID, and the same words quoted in a `docket note` pass.
- Tests cover every listed command for chat, conflict, unknown, coordinator and unlabelled sessions.
  `python3 -B -m unittest discover -s agents/claude-hooks` (166 tests, both changes combined) and
  `task ci:run` pass.
- Cost: nothing on ordinary commands; about 13 ms and one to three Herdr reads on a listed command.

**Not verified:** a live chat and coordinator pair (skills trial), pi (it calls the same shell script, so it
should get the command limits; pi has no Stop hooks), macOS, Herdr answering slowly rather than failing.

## Merge Danger

**Door:** two-way. Revert restores the folder rule and removes the command limits.

**Blast Radius:** every coordinator's turn end and every agent shell command on this machine that is on the
coordinator-only list, as soon as the main checkout syncs. A wrong role check could silence the stalled-Go
reminder or lock a coordinator out of dispatch until reverted from a human terminal. No registered command
changes; nothing to re-register or restart.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
