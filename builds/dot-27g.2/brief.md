# Brief: dot-27g.2

## This build
- Ticket: dot-27g.2
- Coordinator: Herdr terminal t2j8
- Worktree: ~/dev/dotfiles-projects-guard on fix/dot-27g.2-projects-guard
- Main checkout (ticket repo): ~/dev/dotfiles
- Build name (launch owner): dotfiles-projects-guard
- Base: f0bdedb2c01246e7c573ee5f3427da62b812f5cc
- Report: ~/dev/dotfiles/builds/dot-27g.2/report.md
- Test-session model: openai-codex/gpt-6.2-sol

## Goal
Agent shells and edit tools can't write, move, replace or delete docket's `projects.toml` or `projects.local.toml`, or their docket config folder, any more than docket's `config.toml`. Reading them stays allowed.


## Read first
- `AGENTS.md` (this repo): "Claude shell hook" (owner records, `guard paths`).
- Ticket dot-27g.2 and its notes: `docket show dot-27g.2` in the main checkout.
- `agents/claude-hooks/docket-owner.py`: every place `config.toml` is matched. Around lines 94 and 109 (the paths answer's `config` key and expected value), 366 (writer/redirect), 622 (copy/move source) and 1001-1004 (Edit/Write path). Also how `config_home()` honours XDG_CONFIG_HOME.
- `agents/claude-hooks/test_docket_owner.py`: the config.toml tests (pattern to copy).


## Tickets
dot-27g.2

## Skills
`tdd` at the hook's command-line seam (`owner()` helper, docket-owner.py alone; and the Edit/Write path via block-file-write.py as existing tests do), red first, for both files under the default config home and an XDG_CONFIG_HOME override:
1. Refused:
   - writes: redirect `>` and `>>`, `tee`, `sed -i`;
   - placing a file onto them: `cp`, `mv`, `install` and `ln` onto either file;
   - removal: `mv`, `rm` and `trash` of either file and of the docket config folder;
   - the Edit and Write tools on either path.
2. Allowed: `cat`, `rg` and docket's read commands of the files; a `projects.toml` outside the docket config folder (for example `~/dev/x/projects.toml`).
3. Paths answer: when `docket guard paths --json` has keys `projects` and `projects_local` (absolute, resolved like `config`), use them and validate them as `config` is. When absent, fall back to `projects.toml` and `projects.local.toml` in `config`'s folder.


## Decisions already made
- Match only inside docket's config folder, never the bare file name.
- config.toml's behaviour and tests stay unchanged.


## Scope and boundaries
- Allowed: `agents/claude-hooks/docket-owner.py`, `agents/claude-hooks/test_docket_owner.py`, and one AGENTS.md sentence where it lists what the owner guard protects.
- Off limits: docket, skills, live settings, `task claude:hooks`, `task dot:symlink`/`install`/`sync`. Touch no real `~/.config/docket` file; tests use the sandbox.
- No sibling builds in this file.


## Browser checks
None


## Design
None: nothing a user sees changes.


## Done when
- Seam 1 and 3 tests failed before the change; seam 2 passes before and after.
- Gates, in order, from the worktree root:
  1. `nice -n 19 task --concurrency 4 ci:hooks` → OK (includes the house-guard test)
  2. `nice -n 19 task --concurrency 4 ci:run` → `All CI checks passed`
- `git status --short` clean after commit.
- After the final commit, record the listed gates for the paths you touched: `(cd "~/dev/dotfiles" && python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate dot-27g.2 --gate '<command>')`. Repeat `--gate` in order, one per command, no secrets. It runs in ~/dev/dotfiles-projects-guard. Report the exact command list and passing HEAD. If a gate fails, fix it and repeat at the new HEAD.
