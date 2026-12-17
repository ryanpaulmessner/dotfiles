## Summary

```diff
+ The Claude Code shell guard refuses an agent running a command that changes which Claude Code plugins load:
+ claude plugin install, enable, disable, update, uninstall, init, prune (and their aliases),
+ and claude plugin marketplace add, remove, update.
+ Refusal: "leave Claude plugin installs to the owner, with no sessions open".
  Listing plugins, help, reading files under the plugins folder, and messages that only quote
  the command still run.
+ Root agent instructions gain one line: plugins are installed only by the owner with no sessions open;
+ never answer another session's dialog.
```

Why: a plugin installed while sessions are open makes Claude Code show every open session a dialog, and a
session showing a dialog cannot receive messages. On 14 December that left a finished build report unread
for 90 minutes.

## Try it

Live for every Claude Code session on this machine as soon as this merges (the guard runs from the main
checkout). An agent that tries `claude plugin install demo` gets:

```
BLOCKED: leave Claude plugin installs to the owner, with no sessions open
Command: claude plugin install demo
```

You are not affected in your own terminal: the guard only checks agent shells.

## Evidence

**Before:** nothing stopped an agent installing a plugin mid-session.

**After:**

- `python3 -B -m unittest discover -s agents/claude-hooks`: 106 tests, OK. `task ci:run`: all checks passed.
- Coordinator sent 19 commands to the branch's guard as hook input (nothing was executed), no mismatches:
  7 refused (install, the `plugins i` alias, enable behind `env`, update inside `sh -c`, uninstall after a
  global flag, marketplace add, disable after `&&`) and 12 allowed (list, help, install help, reading the
  plugins folder, grep for the word, quoted `hc send` and `docket note` text, a commit message, a prompt
  that mentions the command, a heredoc that prints it).

**Not verified:** no plugin command was run for real, the dialog was not reproduced (owner's choice,
sk-q-29d2348ae9b0e020), and pi's guard was not checked. The build refused more subcommands than the ticket
listed (disable, init, prune, marketplace remove and update) because each also changes which plugins load.

## Merge Danger

**Door:** two-way. Reverting restores the previous guard; no registration change.

**Blast Radius:** every Claude Code agent shell on this machine, immediately on merge. An over-broad match
would block ordinary commands that mention both words; the allow probes above cover the common ones. Future
Claude Code releases may add subcommands or flags the list does not know.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
