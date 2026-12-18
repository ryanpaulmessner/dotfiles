## Summary

Enforce merge and push rules when a Docket ticket folder links to a separate code repo (dot-22c). Repos without a
link keep today's rules.

```text
shell guard, in a checkout a listed ticket folder links as its code repo
  git push (any form, any role)          -> refused; publish pushes the feature branch itself
  gh pr merge into a non-work branch     -> refused
  gh pr merge into the work branch       -> approval check as today (follows require-merge-approval)
in a linked ticket folder
  closeout.py publish                    -> repo coordinator only; builds, owner chats, scoped coordinators refused
anything unreadable or ambiguous         -> refused, naming the reason
```

Links come from the local Docket config and each listed folder's committed `docket.toml`, so no repo names are
tracked here. New module: `agents/claude-hooks/link_guard.py`.

Decisions for you, taken within the ticket's limits:

1. No Docket config file means no links. An existing but unreadable one refuses.
2. A work-branch merge in a linked repo needs your recorded approval only when `require-merge-approval` is on.
   The ticket keeps switching that on as your later step.
3. A listed folder that is missing blocks pushes and merges on that machine until the entry is fixed.

## Evidence

- **Before:** the new tests failed (32 failures), and `--git-dir`, `--work-tree` and `uv run closeout.py publish`
  forms slipped past until found in review.
  **After:** 104 focused hook tests, `task ci:hooks` (245 tests) and `task ci:run` pass.
- A coordinator probe tried 12 wrapper forms of a feature push in a linked code repo (`env`, `nice`, `sh -c`,
  `bash -c`, `xargs`, `eval`, `timeout` and others). All were refused.
- On this Mac the real Docket config has no links: the new check finds none in 0.08 s and refuses nothing.

Not covered: Git aliases, other push tools such as `gh repo sync`, and a wrapper that hides the `closeout.py` name.

## Merge Danger

**Door:** two-way. Revert the commit.

**Blast Radius:** moderate. Only machines whose Docket config lists a linked folder see new refusals, but there a
missing listed folder blocks every push and merge until fixed.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
