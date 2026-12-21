## Summary

The shell guard refused read-only commands such as an `rg` search when quoted text put a backtick right after `<` or `>`. Example: a pattern that names archive/<branch> wrapped in backticks. `shlex` returns the `>` and the backtick as a single token. That token contains a backtick, so `check()` recursed into it and got the same token back, forever. The `RecursionError` was then reported as "Owner action or unclear target".

```diff
 for token in tokens:
   if token has $( or a backtick:
-    check(token)                         # same token again → infinite recursion
+    if token == command:                 # shlex made no progress
+      require_no_command_substitutions(original)   # shfmt on the quoted source
+    else:
+      check(token)
```

The new check parses the original command with `shfmt`. It refuses the command when it contains a real command substitution, or when `shfmt` can't parse it, so the guard still fails closed.

Tickets: dot-yrj

## Try it

Nothing to try until the hooks are reinstalled; after merge, run in Claude Code an `rg -n` whose single-quoted pattern holds archive/<branch> inside backticks. It runs instead of being refused.

## Evidence

- **Before:** `test_dangerous_shell.QuotedSearchPatterns` refused all four quoted searches (the two patterns from the ticket, the exact sk-xr6.33 search, and a backtick after `<`). Each exited 2 with "Owner action or unclear target".
- **After:** `python3 -m unittest test_dangerous_shell test_git_limits` ran 51 tests, all passing. Two cases are still refused: a record write inside a backtick substitution, and a substitution in a redirect target.
- Gates at `372b5ed`: `nice -n 19 task --concurrency 4 ci:hooks` and `nice -n 19 task --concurrency 4 ci:run` both exited 0.

## Merge Danger

**Door:** two-way

**Blast Radius:** guard

The change only affects commands that hit the lexer's fixed point. Before, those commands always crashed; now they are allowed only when the parsed source has no command substitution.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
