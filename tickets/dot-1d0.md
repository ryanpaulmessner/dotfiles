---
id: dot-1d0
title: "Guard hook declares docket consumer contract v1 and docket:install uses the checked installer"
type: chore
status: closed
priority: 2
parent: null
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-21
closed: 2026-12-22
close_reason: "Merged in PR 154 (merge 3455756). From the main checkout after merge: task docket:declare-guard wrote ~/.config/docket/consumer-contract/guard-hook.json {\"version\":1}, and docket-owner.py --check-contract reports v1. Linux docket:install runs scripts/install.py; it named only the skills launcher as behind (exit 201, nothing replaced), so the first v1 docket install waits on skills writing launcher.json. Gates passed at 932f4cb."
stage: "end"
---

## For you

Docket's next install keeps working on this machine. Docket now refuses to install while the dotfiles guard hook hasn't declared that it understands docket's current settings keys, unless you pass an override flag. After this change, `task docket:install` goes through docket's own checked installer and the guard hook declares its version. Updating docket then just works, and a mismatch stops the install with the hook named instead of letting a guard run on keys it doesn't know.

## Why now

docket-nwi.35 merged on 2026-12-21 (docket pull request 507): docket publishes consumer contract v1 with `docket contract --json`. Its rollout order puts dotfiles second, after skills' launcher and before the first v1 docket install on this desktop. Until `~/.config/docket/consumer-contract/guard-hook.json` exists, a docket install names the guard hook as behind and refuses without `--accept-behind guard-hook`. Asked for by the docket coordinator. Details: `builds/docket-nwi.35/report.md` in the docket main checkout.

## Touches

- `agents/claude-hooks/docket-owner.py`: the guard's list of the `docket guard paths --json` keys it understands. It already reads `projects` and `projects_local` (`PROJECT_CONFIG_FILES`, line 79) and `owner_ui_send`. Make the full known set explicit. A check compares it with `guard_paths_keys` from `docket contract --json` (v1: checkout, config, data, data_root, git_common, owner_commands, owner_flags, owner_ui_send, projects, projects_local).
- The install step that registers the hooks (`task claude:hooks`, or a small task it calls) writes `{"version":1}` to `~/.config/docket/consumer-contract/guard-hook.json`, only after that check passes. The path is fixed under home, not `XDG_CONFIG_HOME`. The declaration has to exist before `docket:install` runs; today `install` and `sync` run `docket:install` before `claude:hooks`.
- `Taskfile.dist.yml` `docket:install` (lines 106-118): on Linux, run `python3 scripts/install.py` in the docket checkout instead of `mise ... cargo install --path crates/docket-cli --locked`. The macOS route stays `scripts/mac/install.sh`.
- `task doctor`: report a missing or mismatched declaration.

## Leaves alone

Docket's code and installers. Skills' launcher declaration (`launcher.json`, skills' rollout step). Docket's settings and data. The guard's refusal policy.

## How to check

With docket at or past 3e2e00f5: `docket contract --json` lists `guard-hook`. `task claude:hooks` (or the declaring task) writes `~/.config/docket/consumer-contract/guard-hook.json` containing `{"version":1}`. `task docket:install` runs `scripts/install.py` and finishes without `--accept-behind guard-hook` and without a "behind" warning for the guard hook. A test shows the key check failing when the contract lists a key the guard doesn't know (for example `projects_extra`), so no declaration is written. `task doctor` flags a deleted declaration.

## Risk or cost

Small. Order matters: if `docket:install` runs before the declaration exists, it refuses. That is safe (nothing is replaced), but install and sync have to declare first. Until skills writes `launcher.json`, docket's installer will also name the launcher as behind; that is skills' step, not this ticket. A raw `cargo install` bypasses the contract check, so the Linux route has to change in the same change.

## Visual change

No

## Notes
- 2026-12-21 docket: Backlog: Created without an approved epic
