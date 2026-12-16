## Summary

```diff
- Filing or updating a ticket was refused as "Owner action or unclear target" when its text had
- backticks and angle brackets (such as `ticket=<id>`) and the docket command followed "cd ... &&"
- or was piped into a script. The same command on its own passed.
+ Message text is recognised as data wherever the docket command sits in a chain:
+ after &&, ||, a pipe or a semicolon, and inside braces or a subshell.
```

Cause: yesterday's rule that treats message text as data (dot-rv6) only looked at stand-alone commands.
What counts as message text is unchanged; text inside a command substitution keeps the stricter handling.

## Try it

Nothing for you to run. Coordinators can again file tickets with `cd <checkout> && docket new ... --body '...'`
when the body mentions things like `ticket=<id>`.

## Evidence

**Before:** the skills coordinator's command, replayed verbatim through the installed guard: refused with
`cd ... &&` in front, with a pipe behind, and with both.

**After**, the same replay through the branch's guard: all three pass.

Unsafe twins, each tried in seven chain shapes (cd, pipe, both, semicolon, `||`, braces, subshell), all
still refused:

```
message followed by a real owner Go                 refused x7
redirect into a record folder after the message     refused x7
owner flag as a real argument                       refused x7
double-quoted body with a live command inside       refused x7
second command in the chain that writes a record    refused x7
```

- Coordinator's own run on the branch: the verbatim replay passes; the 26 adversarial commands from dot-rv6
  give exactly the same result as the live guard.
- `task ci:hooks` (181 tests) and `task ci:run` pass. The new regression test had 11 failing cases before
  the fix.

**Not verified:** the installed guard after merge (replayed at close-out), macOS.

## Merge Danger

**Door:** two-way. Revert brings the false refusal back.

**Blast Radius:** agent shell commands on this machine that pass message text to docket inside a chain. It
loosens the guard only for single-quoted message values. No registered command changes; nothing to
re-register or restart.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
