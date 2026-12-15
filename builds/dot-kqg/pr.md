## Summary

```diff
- The merge guard read your approval from docket question records and asked GitHub itself for the
- pull request's latest commit.
+ The guard asks one command, `docket pull show <URL> --json`, and allows a merge only on one exact
+ answer: this pull request, approved by the owner, at the commit pinned on the merge command.
+ Anything else refuses: not approved, an older docket's answer format, extra or missing fields,
+ a failed or slow command. There is no fallback to question records.
  The merge command is unchanged: gh pr merge <n> --merge --repo <owner/name> --match-head-commit <sha>
```

This is the dotfiles half of your decision that every pull request approval becomes one record written only
by the docket window (docket-q-88a102cd1dc3aebb).

## Try it

Nothing for you to run. **Do not expect this to go live when it merges:** it is one of three pull requests
(docket, dotfiles, skills) that merge together and are switched on together afterwards.

1. You approve all three while everything is still the old way.
2. All three merge under the current guards.
3. Merges pause; docket is installed; then I switch this guard on by syncing the dotfiles main checkout.
4. Docket's comparison of both guards shows no mismatches; merges resume.

After that, an agent merging a pull request you have not approved at its current commit sees:

```
BLOCKED: No approval on record for <URL>. Wait for owner approval of the current head.
```

## Evidence

**Before:** two sources of truth (question records and the guard's own GitHub read).

**After:**

- `python3 -B -m unittest discover -s agents/claude-hooks` passes (rerun by the coordinator on the branch),
  and `task ci:run` passes. Tests use a stand-in docket and cover the allowed answer plus each refusal:
  approved false, wrong commit, wrong URL, wrong version, wrong reason, extra, missing or duplicate fields,
  two answers, trailing text, the old answer format, empty output, a failing command with and without an
  error message, timeout, docket missing, a bad or duplicate pin, `--auto`, and a watch-only repo.

**Not verified:** the real new docket command (not installed yet) and a real merge under this guard. The
docket coordinator runs the comparison of both guards after installation.

## Merge Danger

**Door:** two-way, but order-sensitive. If this guard is switched on before the new docket is installed, it
refuses every merge on this machine (it fails closed on the old answer format). Rollback: check the dotfiles
main checkout back out at the previous master commit.

**Blast Radius:** every agent pull request merge on this machine, in every repo, from the moment the main
checkout is synced. Please do not push to or ask for changes on this pull request after you approve it: a
changed commit cannot be re-approved for the current guard once docket's side is installed.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
