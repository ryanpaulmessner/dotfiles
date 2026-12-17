## Summary

Refuse an agent's commit in a work repository when Git would use the wrong email (dot-ebo).

```text
on(git commit)
  if the main checkout is outside the work folder: continue
  find the effective user.email
    last -c or --config-env, then GIT_CONFIG_* settings, then the checkout
  if it is missing, different or cannot be determined: refuse and say how to fix it
  continue with the existing secret and lint checks
```

The refusal never prints an address. Linked worktrees follow their main checkout.

## Evidence

- **Before:** a commit with a mismatched work email was allowed.
  **After:** it is refused, including through `--config-env`, numbered Git settings and includes.
- `task ci:hooks` passed 193 tests. `task ci:run` passed.

Nothing to try by hand: the tests use disposable repositories and synthetic addresses.

**Not covered:** `GIT_AUTHOR_EMAIL`, `GIT_COMMITTER_EMAIL`, `--author`, an `author.email` setting and an inline
`HOME` override can still set another address.

## Merge Danger

**Door:** two-way. Revert the commits.

**Blast Radius:** moderate. Every agent commit in a work repository passes this check. An override the hook cannot
read blocks the commit until it is removed.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
