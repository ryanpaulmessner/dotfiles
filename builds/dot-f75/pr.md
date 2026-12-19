## Summary

The public dotfiles repo no longer shows your home folder path, which includes your user name, in its tracked files. A new check stops a commit from adding it back.

```text
984da1c  rewrite /home/<name>/… → ~/… in 28 tracked files (builds/, docs/, …)
         two example paths in a Hammerspoon doc → /home/<user>/…
15e07b7  scripts/check_home_paths.py: scan the added lines of the staged diff
           fail on /home/<name>/ or /Users/<name>/, printing file:line
           allow /home/linuxbrew/, /Users/Shared/ and /tmp/…/home/…
         run it from lefthook pre-commit and from task ci:run (plus its tests)
```

Git history is unchanged. Skills is doing the same for its repo (sk-3du).

Tickets: dot-f75

## Try it

After merge, in `~/dev/dotfiles`:

1. `git grep -lE '/(home|Users)/[a-z][a-z0-9_-]*/'` lists only `config/zsh/brew.zsh` (Homebrew's `/home/linuxbrew`), two `/tmp` paths in `builds/dot-ttt.32/`, and the check's own test file.
2. Add a line containing your home path to any file, stage it and run `git commit`. The commit should be refused with `<file>:<line>: absolute home path …`.

## Evidence

- **Before:** 24+ tracked files contained the absolute home path. The check didn't exist; the test failed with exit 2.
  **After:** the grep above returns only the four allowed files. A staged `/home/<name>/x` fails with `b.md:2: absolute home path …` and exit 1.
- These still pass: `~/dev/x`, `$HOME/dev/x`, a bare `/home/`, `/usr/share`, scratchpad `/tmp` paths and `/home/linuxbrew/…`.
- The diff parse pins Git's prefixes, because `diff.mnemonicPrefix` otherwise gives `i/` instead of `b/`.
- Gate at `15e07b7`: `task ci:run` passes.

Why a script and not a gitleaks rule: CI's secrets job scans the full history, so a rule would need a baseline entry for every past hit.

## Merge Danger

**Door:** two-way. Revert the commits.

**Blast Radius:**
- Every commit in this repo runs one more fast check.
- It only reads lines being added, so it never blocks a commit for old content.
- A path whose name Git quotes (control characters or quotes) is skipped rather than checked.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
