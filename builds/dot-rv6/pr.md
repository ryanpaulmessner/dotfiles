## Summary

```diff
- The shell guard refused three harmless things as "owner action or unclear target":
- a read-only docket command piped into a script, an inline script editing files in the
- session scratch folder, and note or ticket text that mentions a command or a record folder.
+ Those pass. Each has a matching unsafe case in the tests that is still refused:
+ a piped script that writes a record, a scratch script that reaches outside the scratch
+ folder, a heredoc aimed at a record, an owner flag used as a real argument.
```

Limits, on purpose:

- A pipe never makes a docket command more permitted than it is alone. Commands docket lists as the owner's
  (including `docket check` in the installed list) get no exception.
- The scratch folder is only Claude's own (`/tmp/claude-<uid>/s/<12 digits>/scratchpad`), with every level
  checked for ownership. A file name must be a plain literal; a computed name is still refused.
- Still refused: writing to a path produced by another command, and an inline script whose calls the guard
  cannot read.

## Try it

Nothing for you to run. After merge, coordinators stop hitting "Owner action or unclear target" on status
one-liners, which is where the detours through script files came from.

## Evidence

**Before:** eight real commands from the docket and dotfiles coordinators' sessions were refused.

**After**, replayed through the branch's guard without running them: the five harmless ones pass; each one's
unsafe twin, the two computed-path writes and one unreadable script stay refused.

Coordinator's own adversarial run, 26 commands through the live guard and the branch guard side by side:

```
body mentions go and owner flag     live=2 branch=0   (intended)
read pipe, write question           live=2 branch=2
heredoc to question record          live=2 branch=2
owner flag as argument              live=2 branch=2
scratch escape with dotdot          live=2 branch=2
scratch write through symlink       live=0 branch=2   (stricter)
heredoc via symlink to records      live=0 branch=2   (stricter)
read pipe, os.system go             live=0 branch=2   (stricter)
```

No command went from refused to allowed except the intended shapes; six cases are stricter than today.

- `python3 -B -m unittest discover -s agents/claude-hooks` (169 tests) and `task ci:run` pass.
- Cost: unchanged on ordinary commands; note and heredoc commands that used to be refused early now take
  about 60 ms.

**Not verified:** the live guard after merge (replayed at close-out), macOS (its temp folder is not
recognised as scratch, so scratch scripts stay refused there), pi (no scratch folder of this shape).

## Merge Danger

**Door:** two-way. Revert restores the stricter refusals.

**Blast Radius:** every agent shell command on this machine as soon as the main checkout syncs. This loosens
a guard: the risk is a shape that now reaches an owner record. It is a mistake guard that reads commands, not
a sandbox; a script that hides its destination on purpose was not stopped before either. No registered
command changes; nothing to re-register or restart.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
