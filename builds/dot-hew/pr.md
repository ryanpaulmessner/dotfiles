## Summary

```diff
- Docket is adding `docket new ... --owner-request 'your words'`, which files a ticket that starts
- approved. Docket does not check who runs it, and today the shell guard lets any agent pass that flag.
+ The guard allows the flag only for a live chat session (role=owner-chat) in its own main checkout.
+ Everyone else is refused: coordinators, the global coordinator, builds, unlabelled sessions,
+ sessions outside Herdr, and any session whose role conflicts or cannot be read.
+ "Only the owner's chat session can file an owner request. File the ticket normally with docket new."
```

The flag is caught on any docket command, in both flag forms, through `command`, `env`, a path to the
binary, `bash -c`, `$(...)`, `xargs`, and when held in a variable. The flag written inside note or body text
is data and passes. `--owner` and the other owner flags stay refused for the chat session too.

This must be live before docket's side (docket-79v.2) merges; the docket coordinator is waiting for that.

## Try it

Nothing to run until docket's side and the skills chat session exist. Then, from the chat session, ask for
a small fix: the ticket appears approved "from your message" with your words quoted and an Undo.

## Evidence

**Before:** the live guard returned exit 0 for `docket new 'Probe' --owner-request '...'` from this
coordinator.

**After**, the branch's guard with a stand-in Herdr:

```
coordinator:  BLOCKED: Only the owner's chat session can file an owner request. File the ticket normally with docket new.
build:        BLOCKED: (same)
owner-chat:   exit 0
```

- Coordinator's own run against the real Herdr: ten forms of the flag, each as this coordinator, as an
  unknown terminal and with no Herdr terminal: all 30 refused. Four data and read cases: all pass.
- Tests cover eleven identities and every wrapper form listed above; each refusal was allowed before the
  change. `task ci:hooks` (180 tests) and `task ci:run` pass.
- No real owner request was run anywhere.

**Not verified:** a real chat session passing the flag (none exists on dotfiles yet; stand-in only), docket's
side, pi (it calls the same script; read, not run), macOS. A flag hidden in a variable set by an earlier,
separate command is not seen.

## Merge Danger

**Door:** two-way. Revert reopens the flag to every agent, so revert only together with docket's side.

**Blast Radius:** any agent shell command on this machine that mentions the flag. Ordinary commands pay one
text search. If the role check were wrong in the permissive direction, an agent could file work that starts
approved in your name; it fails closed on anything but a confirmed chat session. No registered command
changes; nothing to re-register or restart.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
