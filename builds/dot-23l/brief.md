# Brief: dot-23l

## This build
- Ticket: dot-23l
- Coordinator: Herdr terminal t2j8
- Worktree: ~/dev/dotfiles-commit-guard-index on fix/dot-23l-commit-guard-index
- Main checkout (ticket repo): ~/dev/dotfiles
- Build name (launch owner): dotfiles-commit-guard-index
- Base: 2e671a4098e8b9ef7c3b99afb41a976923322c41
- Report: ~/dev/dotfiles/builds/dot-23l/report.md
- Test-session model: openai-codex/gpt-6.2-sol

## Goal
The commit guard's `git commit --all` check stops writing Git's index, so it can't race another Git call in the same checkout for `index.lock`. Nothing it allows or refuses changes.


## Read first
- `AGENTS.md` (this repo): "Claude commit hook" and "Checks".
- Ticket dot-23l: `docket show dot-23l` in the main checkout.
- `agents/claude-hooks/block-sensitive-commit.sh` around line 81 (the `all_flag == 1` branch) and its existing tests under `agents/claude-hooks/`.


## Tickets
dot-23l

## Skills
`tdd` at the hook's command-line seam, red first:
1. In a scratch repo (strip inherited `GIT_*` variables) with a modified tracked file, run the guard on a `git commit -a -m x` payload with `GIT_TRACE2_EVENT` pointed at a file; assert no index write events. Fails before the change.
2. Unchanged: an `--all` commit adding a private key or a `~/.ssh` secret path is still blocked; a plain staged commit is still checked.


## Decisions already made
- Change only the `--all` branch to `GIT_OPTIONAL_LOCKS=0 git -C "$repo" -c diff.autoRefreshIndex=false diff HEAD --no-ext-diff`, keeping its `|| git ... diff --cached` fallback. Leave the plain `diff --cached` path alone (skills measured no writes in 20 trials).


## Scope and boundaries
- Allowed: `agents/claude-hooks/block-sensitive-commit.sh` and its test file.
- Off limits: other guards, skills, docket, live settings, `task claude:hooks`, `task dot:symlink`/`install`/`sync`.
- No sibling builds running in this repo.


## Browser checks
None


## Design
None: nothing a user sees changes.


## Done when
- Seam 1 test failed before the change and passes after; seam 2 passes before and after.
- Gates, in order, from the worktree root:
  1. `nice -n 19 task --concurrency 4 ci:hooks` → OK
  2. `nice -n 19 task --concurrency 4 ci:run` → `All CI checks passed`
- `git status --short` clean after commit.
- After the final commit, record the listed gates for the paths you touched: `(cd "~/dev/dotfiles" && python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate dot-23l --gate '<command>')`. Repeat `--gate` in order, one per command, no secrets. It runs in ~/dev/dotfiles-commit-guard-index. Report the exact command list and passing HEAD. If a gate fails, fix it and repeat at the new HEAD.
