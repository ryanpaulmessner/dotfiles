## Summary

The guard's built-in list of docket records stored in Git includes docket's new `docket/review` record from docket-u0h (docket #411). That record holds your draft review comments. Agents' writes to it stay refused even when docket's own `guard paths` answer is missing or older.

```diff
 MINIMUM['git_common']
   {..., 'docket/steps', 'docket/work-branch'}
+  {..., 'docket/review', 'docket/steps', 'docket/work-branch'}
```

`docket review report` is an agent command, so it stays allowed.

Tickets: dot-1kz

## Evidence

There's nothing to try by hand; this only changes the guard's built-in fallback list.

- **Before:** in `test_review_record_is_built_in`, three cases each wrote to the new record and were allowed (exit 0):
  - with an answer that omits it;
  - on fallback;
  - from a linked worktree.

  **After:** all three are refused. `docket review report demo-1 --note notes/a.md` is still allowed. `test_docket_owner` passes 53/53.
- Review verdicts (Accept, Send back) were already covered, so no new rule was needed:
  - They're answers stored in `docket/questions`, which is already protected.
  - Only docket's window writes them.
  - `docket question answer` and `docket ui send answer` have no review option, and both are owner-only for agents.
  - docket itself refuses an agent answer to a review.
- Gates at `5ef35ce`: `task ci:hooks` (232 tests and the house-guard test) and `task ci:run` pass.

Found, not changed here: docket's live answer also lists `docket/jev`, which the built-in list lacks.

## Merge Danger

**Door:** two-way. Revert the commit.

**Blast Radius:** none today. Docket's live answer already lists `docket/review`; this only covers the fallback.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
