# Brief: dot-1d0

## This build
- Ticket: dot-1d0
- Coordinator: Herdr terminal t5cb
- Worktree: ~/dev/dotfiles-worktrees/dot-1d0-docket-contract on chore/dot-1d0-docket-contract
- Main checkout (ticket repo): ~/dev/dotfiles
- Build name (launch owner): dot-1d0-docket-contract
- Base: d80263d65afeca270637a3cac3272db9691cf92e
- Report: ~/dev/dotfiles/builds/dot-1d0/report.md
- Test-session model: openai-codex/gpt-6.2-sol

## Goal
`task docket:install` on Linux runs docket's own checked installer, and the dotfiles guard hook declares docket consumer contract v1 (`~/.config/docket/consumer-contract/guard-hook.json` = `{"version":1}`) only after checking it understands every `guard_paths_keys` entry. Install and sync declare before they install docket, and `task doctor` reports a missing or mismatched declaration.


## Read first
- `AGENTS.md` in the repo root (sections "Agent hooks", "Claude shell hook", "Checks").
- The ticket: `docket show dot-1d0`.
- Docket's contract, at its checkout `~/dev/utils/docket` (main at 3e2e00f5): `crates/docket-core/src/consumer_contract.json` (the v1 contract: consumers, `guard_paths_keys`), `scripts/install.py` (how it checks declarations and the `--accept-behind` flag), `scripts/test_consumer_install.py`, and `docs/coordinator.md` (consumer contract section). Read only; never edit docket.
- `agents/claude-hooks/docket-owner.py` (line ~79 `PROJECT_CONFIG_FILES`, the `docket guard paths --json` read at ~109, `owner_ui_send`).
- `Taskfile.dist.yml` `docket:install` (lines ~106-118) and `taskfiles/dotfiles.yml` install (~125) and sync (~161), where `:docket:install` runs before `:claude:hooks`.
- The `task doctor` implementation and how it reports a failed check.


## Tickets
dot-1d0

## Skills
Use `tdd`. Seams: a pure function in or beside `docket-owner.py` that takes a contract's `guard_paths_keys` and returns the unknown keys (empty means declare), with tests in `agents/claude-hooks/` so `task ci:hooks` discovers them. Red first: a contract with `projects_extra` gives an unknown key and no declaration file is written; the v1 key list writes `{"version":1}`. Test the writer with a temporary HOME. Strip inherited `GIT_*` from any scratch Git subprocess. Probe the real installer (rule 9 in the root AGENTS.md): read `scripts/install.py --help` and run it only in a way that does not replace the installed docket binary, unless the run is the final check below.


## Decisions already made
- Bootstrap: the docket installed on this machine predates the contract and has no `docket contract` command. The key check compares against the contract of the docket being installed: `docket contract --json` when it exists, otherwise `crates/docket-core/src/consumer_contract.json` in `$DOCKET_DIR` (default `~/dev/utils/docket`). If neither is readable, write nothing and say why.
- The declaration path is `$HOME/.config/docket/consumer-contract/guard-hook.json`, fixed under HOME, not `XDG_CONFIG_HOME`. Write it atomically.
- Leave `launcher.json` alone: that is skills' step. Until skills writes it, docket's installer still names the launcher as behind. Report what it prints; don't add `--accept-behind` to the task.
- macOS keeps `scripts/mac/install.sh`. The declaration runs on both platforms.
- A key mismatch fails the declaring task loudly; it does not silently skip.


## Scope and boundaries
Allowed: `agents/claude-hooks/docket-owner.py` or a new helper beside it with its tests, `Taskfile.dist.yml`, `taskfiles/*.yml` (install and sync order, the declaring task, doctor), the doctor script, and the matching lines of `AGENTS.md`. Off-limits: `agents/claude-hooks.json` and `~/.claude/settings.json` (no new hook registration), the docket checkout, docket's config and data, `role_commands.py` and `coordinator.py`. Sibling build in this repo: dot-t1g (a guard check for `hc kill` in `role_commands.py` and `test_roles.py`); you shouldn't need those files. Don't run `task install` or `task sync` as a whole.


## Browser checks
None


## Design
None: nothing a user sees changes


## Done when
- The key-check tests pass, including the `projects_extra` refusal.
- Running the declaring task writes `~/.config/docket/consumer-contract/guard-hook.json` with `{"version":1}`; `task doctor` flags it after you move it aside, and passes once it is back. Record both outputs.
- `task docket:install` runs `scripts/install.py` on this machine and prints no "behind" line for the guard hook. Record its full output, including any launcher line, and the `docket --version` before and after.
- Gates, in order: `task ci:run`, then `task ci:hooks`. Both pass. A `ci:hooks` skip line for node or the skills checkout is not a pass: report it.
- Small: yes.
- After the final commit, record the listed gates for the paths you touched: `(cd "~/dev/dotfiles" && python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate dot-1d0 --gate '<command>')`. Repeat `--gate` in order, one per command, no secrets. It runs in ~/dev/dotfiles-worktrees/dot-1d0-docket-contract. Report the exact command list and passing HEAD. If a gate fails, fix it and repeat at the new HEAD.
