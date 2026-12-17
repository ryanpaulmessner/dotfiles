## Summary

```diff
- The agent guards kept their own copies of two lists docket owns: where your records live, and
- which docket commands only you may run. Docket's data folder entries pulls, remote, requests.json
- and sent-back, and the Git folder docket/kept, were not protected.
+ The guards ask docket (`docket guard paths --json`), so those five are protected now and a new
+ record folder or owner command is covered without a dotfiles change.
+ The merge guard asks docket which checkout a pull request belongs to (`docket pull checkout`),
+ replacing its own loop over Git remotes. The approval check and the pinned commit are unchanged.
+ If docket cannot answer (your decision): edits and ordinary commands are judged by the built-in
+ list, exactly as before this change; docket commands are refused with one line naming the fix.
```

## Try it

Nothing for you to run on this machine. **On the Mac:** once it has this commit, agents cannot run docket
commands there until its docket has the new query. In your own terminal on the Mac:

```
task -d ~/dev/dotfiles docket:install
docket guard paths --json
```

Expect a JSON object listing folders and commands. Agent edits on the Mac keep working either way.

## Evidence

**Before:** hard-coded lists in `docket-owner.py`; the build's comparison with docket's live answer found
the five unprotected entries above.

**After**, probed by the coordinator through the real shell guard on the branch:

```
real docket:     touch <data folder>/pulls/x      -> BLOCKED: Owner action or unclear target ...
real docket:     docket ready                     -> allowed
failing docket:  edit README.md, mkdir, cd into the docket folder, a message naming docket -> allowed
failing docket:  docket ready                     -> BLOCKED: Check docket guard paths --json and run task docket:install if outdated.
failing docket:  touch <data folder>/approvals/x  -> BLOCKED: Approvals come only from the owner ...
failing docket:  touch <data folder>/pulls/x      -> allowed (the accepted cost of falling back)
```

- Replay of about 15,400 past agent commands through the old and new guard: with the installed docket, zero
  changed verdicts. With a failing docket, no refusal became an allow; 3,814 commands became refusals, all of
  them docket commands except 3 where an unknown shell function takes a docket word (refused on purpose).
- `python3 -B -m unittest discover -s agents/claude-hooks`: 142 tests, OK (rerun by the coordinator).
  `task ci:run` passed.
- Cost with the installed docket, median of 21 runs: an ordinary command 44.0 to 45.8 ms; a docket command
  44.3 to 57.3 ms.

**Not verified:** a real merge through `pull checkout` (the next approved merge after this one exercises it),
macOS, pi's guard (skills repo, out of scope). The outage path uses a list of programs known to take a path
rather than run it; a program missing from that list is refused during an outage, never allowed.

## Merge Danger

**Door:** two-way. Revert restores the built-in lists and the remote loop.

**Blast Radius:** every agent shell command, edit and merge on this machine once the main checkout is synced.
A wrong answer from docket could only add refusals. If the merge guard's new checkout lookup misbehaves, agent
merges are refused until it is fixed from a human terminal or reverted.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
