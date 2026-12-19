## Summary

Codex sessions now run the house shell guards. `block-dangerous-shell.sh` and `block-sensitive-commit.sh` run on every Bash call, so bare `rm`, pushes to main and the docket owner checks behave as they do in Claude Code and Pi.

```text
task codex:hooks                        (in install and sync, after claude:hooks)
  merge agents/codex-hooks.json into $CODEX_HOME/hooks.json (default ~/.codex)
    owns only the fragment's two command strings; other user hooks stay
  smoke-test each command: harmless payload exits 0, bare `rm x` exits 2
  codex app-server hooks/list -> key, currentHash for our two hooks
  config/value/write hooks.state."<key>".trusted_hash   (your answer A, dot-q-4365e3373d3c4054)
task doctor -> codex-hooks.py --check: both hooks present, enabled, trusted, and runnable
```

Codex ignores a hook until it's trusted, without warning. It also runs the command anyway when a hook can't run. So the task records trust for exactly these two hooks, through Codex's own API with no hand-made hashes. Doctor fails unless both hooks are registered, trusted and working.

Tickets: dot-jip

## Try it

After merge, from the dotfiles main checkout:

1. Run `task codex:hooks`. It should print `Codex hooks: trusted the house shell guards`.
2. Run `task doctor`. Its "Codex hooks" section should say `current`.
3. In a new Codex session, ask it to run `rm x`. Codex should show `BLOCKED: bare rm is blocked; …`.

For a non-Main Omarchy Codex account, run `CODEX_HOME=<that account's home> task codex:hooks`.

## Evidence

Real `codex exec` (Codex 0.178) in a scratch home:

- **Before:** with the hooks registered but not trusted, `rm x` ran and deleted `x`. `--check` reported `… is untrusted; run task codex:hooks`.
  **After** the task:
  - `rm x` was refused with `Command blocked by PreToolUse hook: BLOCKED: bare rm is blocked; …`.
  - `git push origin main` was refused with `BLOCKED: agents may only push a named feature branch …`.
  - `ls` ran, and `x` survived.
- `config.toml` gained only the two `hooks.state` entries. Comments, `[projects]` and an unrelated hook state were unchanged.
- `task doctor` printed `Codex hooks: current`. After one entry was removed it reported `PreToolUse out of date; run task codex:hooks` and counted a failure.
- `scripts/test_codex_hooks.py`: 19 tests with a fake app server. 15 of 18 failed before the script existed. They cover:
  - the merge keeps other hooks;
  - a second run changes nothing;
  - `--check` catches a removed, changed, untrusted or disabled hook;
  - a missing hook link, Python older than 3.14, or a broken app server makes the task fail.
- Gate at `2dc9cc8`: `task ci:run` passes.

Not verified: the interactive Codex app (same hook engine as `exec`), and macOS.

## Merge Danger

**Door:** two-way. Revert, then remove the two entries from `~/.codex/hooks.json`.

**Blast Radius:** Codex sessions once the task runs.
- Codex now refuses what Claude Code refuses.
- Doctor gains a Codex section. On machines without Codex it prints `codex not found` and passes.
- Codex's hook APIs are marked experimental. If they change, the task fails loudly, and Codex still runs commands unguarded until it's fixed.
- `apply_patch` edits stay unguarded, as AGENTS.md notes.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
