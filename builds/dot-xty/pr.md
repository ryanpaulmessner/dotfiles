## Summary

The guard scripts under `agents/claude-hooks/` are linked into `~/.claude/hooks` but Claude Code was never told to run them: live settings register only the Stop reminder. Pi calls the scripts itself, so pi builds are guarded and Claude Code sessions are not. This adds a tracked registration and a task that merges it.

```text
agents/claude-hooks.json          # hooks-only fragment
  PreToolUse Bash -> block-dangerous-shell.sh, block-sensitive-commit.sh   (15 s, fail closed)
  Stop            -> recorded-asks.py                                      (5 s)
scripts/claude-hooks.py           # merge fragment into ~/.claude/settings.json
  owns only the exact command strings in the fragment
  keeps every other key, hook and group; atomic replace, only when something changed
  refuses unless ~/.claude/hooks links to this checkout and every script is runnable
task claude:hooks                 # run the merge; also called by install and sync
task doctor                       # new "Claude Code hooks" check (--check, read-only)
```

## Try it

Nothing is applied by merging. After merge, from the main checkout:

```sh
task claude:hooks     # expect: Claude hooks: updated PreToolUse in ~/.claude/settings.json
task doctor           # expect: Claude hooks: current
```

Then start a fresh Claude Code session and ask it to run `rm --version`: it should be refused with the bare-rm reason. `git status --short` should run.

## Evidence

- **Before:** in a scratch Claude Code 2.1.337 session with no registration, `rm --version` ran and printed a version.
  **After:** with the fragment loaded the same call is blocked (exit 2, bare `rm` reason) and `git status --short` is allowed; a commit with a staged Windows user path is blocked and a clean one allowed. A missing script blocks the call instead of letting it through.
- `scripts/test_claude_hooks.py`: 8 tests (empty settings, owner settings preserved, foreign hooks kept, stale duplicates replaced, no-op, invalid input, missing scripts, read-only check), OK. `task ci:run`: `✅ All CI checks passed`. Both re-run by the coordinator, who also read the merge script and fragment.
- **Not verified:** the live settings (untouched until the task is run); the Stop reminder in a real session (its own six tests cover it); a real timeout. Claude Code's Edit and Write tools stay unguarded until dot-hal, which builds on this.

## Merge Danger

**Door:** two-way

**Blast Radius:** agents

Merging changes nothing live. Running `task claude:hooks` makes every Claude Code Bash call pass through the guards and fail closed: if `~/.claude/hooks` breaks later, Bash is blocked in every session until it is repaired from a normal terminal. To undo, remove the PreToolUse group from `~/.claude/settings.json`.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
