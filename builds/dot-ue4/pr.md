## Summary

```diff
+ No agent can create, change or remove a pull request approval record. Both guards refuse every
+ write under docket/approvals/ in any Git common directory (shared by linked worktrees) and under
+ the XDG data home, whether from a shell command or from the Edit, Write and NotebookEdit tools.
+ Refusal: "Approvals come only from the owner selecting Approve on docket's Pull requests screen.
+ Do not ask for approval."
  Reading those folders, and writing anywhere else, works as before.
+ The shell guard now passes that specific message through (one new exit-code branch); every
+ existing refusal message is unchanged.
```

This is the write protection docket's switch to one approval record per repo waits on (owner decision
docket-q-eb159f21be0f3571). The merge guard still reads approvals the way it does today.

## Try it

Nothing for you to run: the guards only act on agent shells and file tools, and are live from the main
checkout as soon as this merges. An agent that tries to write an approval gets:

```
BLOCKED: Approvals come only from the owner selecting Approve on docket's Pull requests screen. Do not ask for approval.
Command: echo x > .git/docket/approvals/o/r/1/abc.json
```

## Evidence

**Before:** nothing protected these folders; the first red test showed a Write to an approval path allowed.

**After:**

- `python3 -B -m unittest discover -s agents/claude-hooks`: 116 tests, OK. `task ci:run`: all checks passed.
  Refusals cover registered and unregistered repos, linked worktrees, bare Git directories, symlink aliases,
  default and relocated data homes, all three file tools, redirects, cp, mv, ln, tee, mkdir, touch, removal
  and inline scripts. Allowed: reads, copying out, sibling folders, source folders that merely share the name.
- Blast-radius check by the coordinator: the owner check now parses every shell command, where before it
  skipped commands that named no record. I replayed all 1,165 distinct shell commands from this repo's past
  sessions through the old and new check, as hook input only: zero verdict changes, and total time 25.3
  seconds before against 26.5 after.

**Not verified:** installed Claude Code or pi sessions after merge, and the docket window actually
publishing a receipt (docket's later step). No real approvals folder was created anywhere. As before, this
deters mistakes by literal commands; it is not a sandbox against arbitrary programs.

## Merge Danger

**Door:** two-way. Reverting restores the previous guards; no registration change.

**Blast Radius:** every agent shell command and file-tool write on this machine, immediately on merge. The
main risk is a new false refusal on ordinary commands; the replay above is the evidence against it.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
