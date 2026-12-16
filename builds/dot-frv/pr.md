## Summary

```diff
- An agent could write you a step for another machine with a long chained command to type there.
- You have no clipboard between machines, so such a step could only be answered "cannot do".
+ The shell guard refuses a step that names a machine when a command in it is longer than
+ 60 characters or contains &&, | or ;. The agent is told:
+ "Use one short tracked command on that machine, or ticket it first."
```

Applies to `docket step create` and the skills `ask.py step` wrapper, with either flag form and in any
order. A command or machine name built from a shell variable is refused too, because the guard cannot
measure it. Steps that name no machine are untouched.

## Try it

Nothing for you to run. After merge, the next step an agent files for another machine carries one short
command per action, or the agent tickets a script first.

## Evidence

**Before:** the guard allowed the 230-character chained command from skills step `sk-s-f44fd557af46aca6`.

**After:** the same command through the branch's guard:

```
BLOCKED: Use one short tracked command on that machine, or ticket it first.
```

- The short example from the ticket passes, and the long command with no machine named passes.
- Coordinator probes on the branch: `--run='ls -l | head -1'` with `--machine=work_mac` is refused; the same
  text quoted inside a ticket note is allowed.
- 13 new tests, each refusal red before the change. `python3 -B -m unittest discover -s agents/claude-hooks`
  (155 tests) and `task ci:run` pass.
- Cost: about 11 ms more on commands that mention a step and a machine; ordinary commands unchanged.

**Not verified:** the live guard after merge (replayed at close-out), macOS, pi (it calls the same script, so
it should get the check; not exercised). The legacy single copy field is not checked.

## Merge Danger

**Door:** two-way. Revert removes the check.

**Blast Radius:** every agent shell command on this machine that files a step naming a machine, in Claude
Code and pi. A legitimate short command with a pipe is refused and must become a tracked script first. No
registered command changes; nothing to re-register or restart.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
