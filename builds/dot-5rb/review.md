# Review: dot-5rb

Author and reviewer: coordinator (self-build, no independent review).

## Standards

- One splitter, `commit_words.py`, replaces the two `shlex` parsers in the commit checks.
- It runs `shfmt` from the hook directory with a 3-second limit, like the other guard parsers.
- No open findings.

## Spec

- The refused `rm` message names a program that exists on the machine. Which deletes are allowed has not changed.
- Heredoc text passes when a program that only reads it receives it (`cat`, `tee`, `git`, `gh`, `docket`, `jq`, Python).
- Heredoc text is still checked when the command also names a shell, runs a script by path, uses a variable as the
  program, or the heredoc contains a command substitution.
- Unclosed quotes are refused, with or without a heredoc.

## Beyond the ticket

Reading the parsers showed real commits that were not checked. All are fixed and tested:

- The secrets scan treated newlines as spaces, so `git commit` on its own line after another command was not scanned.
- Both checks dropped the rest of the line after a `#` inside a word, and a comment joined two lines together.
- `git` and `commit` split by a backslash-newline were missed.
- The lint check missed `git commit>log`.

## Risk

- A command with a heredoc or `#` that mentions `git` and `commit` is now refused if `shfmt` is missing, times out or
  cannot read it. Unread text could otherwise hide a commit behind paired quotes.
- A script written with a heredoc and run by an unlisted program, such as `make`, is not checked. The guard cannot see
  a script written with the file tool either.
- The secrets scan now sees commits it used to miss, so some commits may be refused for the first time.
