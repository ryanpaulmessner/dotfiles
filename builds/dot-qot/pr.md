## Summary

The merge guard refuses squash and rebase merges, so every merge keeps the PR's commits and the head you approved. Asked for by docket's merge-strategy spec (decision 22).

```diff
 target(args)                      # flag loop, before any approval lookup
   --auto                     -> refuse
+  --squash, --rebase (also =true/=false), -s, -r, or short combos containing s or r (-sd, -dr, -ms)
+                             -> refuse: "Use --merge, not <flag>. Squash and rebase rewrite the pull request commits."
-  -[dmrs]+ | --admin|--delete-branch|--disable-auto|--merge|--rebase|--squash   -> allowed
+  -[dm]+   | --admin|--delete-branch|--disable-auto|--merge                     -> allowed
```

AGENTS.md's merge paragraph says the same. Skills' house-guard and the agy hook run this guard, so they're covered too. Skills changed its test's examples to `--merge` first (sk-vaj).

Tickets: dot-qot

## Try it

Run `gh pr merge 1 --squash --repo rpmessner/dotfiles --match-head-commit 0000000000000000000000000000000000000000` from a Claude Code session after merge. It should be refused with "Use --merge, not --squash" before any PR lookup.

## Evidence

- **Before:** `test_squash_and_rebase_refused_before_lookup` failed in 11 subtests; `--squash`, `-sd` and the other spellings went on to the approval lookup.
  **After:** all 11 are refused and no lookup runs.
- `test_plain_merge_flags_allowed` passes before and after (`--merge`, `-m`, `-md`, `-d`, `--delete-branch`, `--admin`). `test_merge_approval` passes 34/34.
- Gates at `ce2fe52`: `task ci:hooks` (including skills' house-guard test, 241 OK after sk-vaj) and `task ci:run` pass.

## Merge Danger

**Door:** two-way. Revert the commit.

**Blast Radius:** every `gh pr merge` run by Claude Code, pi and agy builds. It only narrows what's accepted. After merge, the docket coordinator files a step for you to turn off squash and rebase in GitHub's settings.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
