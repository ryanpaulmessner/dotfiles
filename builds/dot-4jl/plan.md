# Plan: dot-4jl

Small coordinator build, one pull request. Branch `fix/dot-4jl-guard-contract`. No design round. Starts only after the owner sets Go.

## Change

1. `agents/claude-hooks/docket-owner.py`: split `read_inventory` so that parsing takes the raw answer and can run without calling Docket. Same accept and refuse behavior.
2. `scripts/claude-hooks.py`: record contract version 1 and its ten settings keys. After the link, tool and script checks pass:
   - build a version 1 answer with those keys and pass it through the installed guard's parser
   - if `docket` is installed, require the guard to accept its live `guard paths --json` answer too
   - on success write `{"version":1}` atomically to `~/.config/docket/consumer-contract/guard-hook.json`
   - on failure exit nonzero and leave no declaration this guard doesn't support
3. `--check` (used by `task doctor`) writes nothing and fails when the declaration is missing, malformed or a different version.
4. `AGENTS.md`: say that `task claude:hooks` writes the declaration and when.

The path is under `$HOME/.config`, as in Docket's contract, even when `XDG_CONFIG_HOME` is set. Leave a symlinked declaration alone and report it.

## Tests

In `scripts/test_claude_hooks.py`, with a scratch home and a stub `docket`:

- install writes exactly `{"version":1}`, and a second run changes nothing
- a parser that rejects a version 1 key, or a live answer the guard refuses, writes nothing and fails
- `--check` never writes, and reports missing, malformed and outdated files
- failed link, tool or script checks write nothing

Gates: `task ci:push`, `task ci:run`.

## After merge

Sync the main checkout, run `task claude:hooks`, then `task doctor`. Confirm Docket's own check no longer names the guard hook, then send the Docket chat one line.
