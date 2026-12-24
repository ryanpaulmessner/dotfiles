## Summary

Stop two wrong refusals in the shell guards, and check some commits that the guards used to miss.

```diff
 block-dangerous-shell.sh
-  bare rm is blocked; use /usr/bin/rm        # does not exist on macOS
+  bare rm is blocked; use /bin/rm            # on macOS; /usr/bin/rm where it exists

 block-sensitive-commit.sh
   lint-approval.py
-    own shlex splitter
+    commit_words.segments()
   secrets scan
-    own shlex splitter
+    commit_words.segments()
```

How the shared splitter treats heredoc text:

```text
heredoc in a command that mentions git and commit
  shfmt cannot read the command         -> refuse
  command also runs a shell or script   -> check the text as commands
  text contains $(...)                  -> check the text as commands
  read by cat, tee, git, gh, docket,
  jq or Python                          -> skip the text
  anything else                         -> check the text as commands
```

**Commits that were not checked before:** the secrets scan skipped a `git commit` on its own line after another command. Both checks skipped a commit after a word containing `#`, or one split by a backslash at the end of a line. The lint check skipped `git commit>log`.

Tickets: dot-5rb

## Try it

In an agent session, write a file from a quoted heredoc whose text says `git commit isn't run here`. It should pass.

## Evidence

- **Before:** that heredoc is refused with "Cannot verify docket lint approval" and "No closing quotation".
- **After:** it passes. A real commit before or after it is still checked, and so is heredoc text sent to a shell.
- **Tests:** all 108 tests for the two guards pass on macOS, including new ones for each case above.
- **Past commands:** the old and new splitters were compared on 47 real commands. Three wrong refusals went away, no command was newly refused, and the number of commits found was otherwise the same.
- **Not verified:** nothing was run on Omarchy.

## Merge Danger

**Door:** two-way

**Blast Radius:** agent tooling

The guards are live as soon as the main checkout updates. Some commits may be refused for the first time because the secrets scan now sees them. A command with a heredoc or `#` that mentions a commit is refused when `shfmt` is missing or cannot read it.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
