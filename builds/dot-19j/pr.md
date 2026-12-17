## Summary

Refuse agent commits in work repositories when Git would record the wrong author or committer address (dot-19j).
Until now the guard checked only `user.email`, which other settings can outrank.

```text
commit in a work repository
  committer address = GIT_COMMITTER_EMAIL, else committer.email, else user.email
  author address    = --author, else GIT_AUTHOR_EMAIL, else author.email, else user.email
                      (amended or reused commits keep the author they already have)
  either one wrong, empty or unknown -> refuse, without printing an address
```

- `--author` for a colleague is refused. The owner makes those commits.
- A Git config include supplied with the command is refused unless both addresses are set explicitly and match.
- `.gitignore` gains Pi's model router state, which broke the formatting check.

## Evidence

- **Before:** the new tests run against the old guard gave 50 assertion failures. Wrong addresses were allowed.
  **After:** the 16 work email tests pass, as did all 199 guard tests.
- A separate review sent 24 commands through the real hook. Wrong addresses were refused. Ordinary, amended and
  personal repository commits passed.
- The order of precedence was confirmed with `git var` in a disposable repository.

Not covered: commits made by other Git commands, such as cherry-pick or rebase.

## Merge Danger

**Door:** two-way. Revert the commit.

**Blast Radius:** small. Only agent commits in work repositories can newly be refused.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
