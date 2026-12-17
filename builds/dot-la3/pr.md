## Summary

```diff
- Your Approve was recorded against the pull request's address only: commits pushed after you
- approved still merged under that approval.
+ A merge is allowed only when your Approve was recorded for the commit that is still the pull
+ request's latest. Any push after approval means you are asked again on the Pull requests screen.
+ The merge command must pin that commit, so GitHub itself refuses a push that races the merge:
+ gh pr merge <number> --merge --repo <owner/name> --match-head-commit <sha>
+ Approvals recorded without a commit (everything before docket's update) no longer authorise a merge.
+ --auto is refused.
```

This is the dotfiles half of docket's change (docket-fq7), which makes Approve record the commit you were
shown.

## Try it

Nothing for you to run. After this merges, approve a pull request as usual; I merge it with the pinned
command. If anything is pushed to it after your Approve, the guard refuses with:

```
BLOCKED: The approved head differs from the current head for <pull request URL>. Checked <checkout>.
The owner must approve again on the Pull requests screen.
```

## Evidence

**Before:** on 14 December I pushed a second commit to pull request 76 before you approved; had the order
been reversed, the guard would have let the unapproved commit merge.

**After:**

- `python3 -B -m unittest discover -s agents/claude-hooks`: 111 tests, OK (rerun by the coordinator).
  `task ci:run`: all checks passed.
- Replayed through the shell hook with scratch repositories, a fake docket and a fake gh: matching commit
  with pin allowed; moved head, approval without a recorded commit, pull request not open, gh failing,
  missing pin, duplicate pin, wrong pin and `--auto` each refused with a message saying what to do.

**Not verified:** real docket approvals in the new format, a real pinned merge, and GitHub refusing a racing
push. Docket's own comparison of the two guards is rerun by the docket coordinator after merge.

## Merge Danger

**Door:** two-way, but urgent to reverse if wrong: reverting the commit restores the old rule.

**Blast Radius:** every pull request merge by an agent on this machine, in every repo, immediately on merge.
It must not merge before docket's half is installed here, or no approval will carry a commit and every merge
will be refused. Pull requests you approved before this lands will need a fresh Approve.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
