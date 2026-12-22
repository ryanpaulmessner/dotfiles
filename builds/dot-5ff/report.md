## Summary

```diff
- .github/workflows/ci.yml: 11 jobs on GitHub runners
+ task ci:run: existing commit checks plus Taskfile loading and installer syntax
+ task ci:hooks: full local guard suite
```

## Evidence

Inventory against `01165a3d00cce99c532522b04221b344dd04a497`, before editing:

| Hosted job | Hosted check command | Local coverage and action |
| --- | --- | --- |
| `secrets` | `gitleaks git --config .gitleaks.toml --redact --no-banner --verbose .` (full checkout) | **Covered.** `task dot:leaks` (`taskfiles/dotfiles.yml`, `leaks`) uses `gitleaks git -v --redact --config .gitleaks.toml .` with the same `.gitleaksignore` baseline; `lefthook.yml` separately scans staged changes. |
| `yaml-lint` | `yamllint --strict --config-file config/yamllint/config .` via `karancode/yamllint-github-action@v2.0.0` | **Covered.** `task ci:yaml:lint` (`taskfiles/ci.yml`) uses the same options and config, via `ci:run`. |
| `lua-formatting` | `stylua --check .` (v2.0.2) via `JohnnyMorganz/stylua-action@v4` | **Covered.** `ci:fmt:check`, called by `ci:run`, checks `.lua` with pinned StyLua via the `dprint.json` exec plugin. dprint applies its own exclusions, including vendored Spoons. |
| `lua-diagnotics` (workflow spelling) | `find config/nvim/lua -name "*.lua" -exec nvim --headless -u NONE -c "luafile {}" -c "quit" \; 2>&1 \| grep -i error \|\| true` | **Covered.** `ci:lua:lint` is the same command via `ci:run`; it is advisory in both places. |
| `shell-lint` | Pinned `ludeeus/action-shellcheck` runs `shellcheck --format=gcc "$file"` per matched file, configured with `ignore_paths: './iterm/TerminalVim.app/'` and `ignore_names: '*/**/*.zsh zshrc'`. | **Covered, with one moved input.** `ci:shell:lint` via `ci:run` runs ShellCheck on `.sh`/`.bash` and extensionless Bash matches. Add `config/carapace/bridge/bash/.bashrc`, selected by the hosted action's name rules but missed by the local globs. Keep zsh files out of local ShellCheck. |
| `spelling` | `codespell --count --skip docs,tickets,builds,questions,steps --ignore-words-list fo,nevers` via pinned `codespell-project/actions-codespell` | **Covered by `typos`; drop the second scanner.** `ci:spelling:lint` via `ci:run` uses `typos` and `.typos.toml`, which excludes the same record directories. Dictionaries differ. The installer does not provision `codespell`. |
| `brewfile-lint` | `brew bundle check \|\| true` | **Dropped.** It checked installed bundles on macOS, and `\|\| true` masked every failure. There was no effective syntax gate to preserve. |
| `taskfile-lint` | `task --list` | **Move into `ci:taskfile:lint`, via `ci:run`.** Task is already installed; the command loads the root Taskfile and includes. No existing commit check runs it explicitly. |
| `guard-tests` | `python3 -c 'import sys; assert sys.version_info >= (3, 14)'`, `/usr/bin/python3.14 --version`, `shfmt --version`, `jq --version`, `task ci:hooks` | **Covered.** `task ci:hooks` already runs full Python discovery and adds the pi suite when available. Runner installation and version-printing steps are not separate local checks. |
| `installation-test` | `bash -n setup.sh`; `find installer -type f -name "*.sh" \| while read -r script; do echo "Checking $script..."; bash -n "$script"; done` | **Move into `ci:installer:lint`, via `ci:run`.** This is syntax only, so it doesn't need a fresh runner. Ensure any invalid installer script fails the task, not just the last script in traversal order. |
| `editorconfig-lint` | The workflow's `editorconfig-checker/action-editorconfig-checker@main` step installs the binary; `editorconfig-checker` runs only under `if: failure()`. | **Dropped.** The action only provisioned the binary, so the workflow had no normal-path compliance check. The repo does not install `editorconfig-checker`; keep existing dprint formatting. |

Before: `.github/workflows/ci.yml` ran on pushes to `master` and on pull requests. After: `git ls-tree -r --name-only HEAD -- .github/workflows` returned no paths.

- `task ci:taskfile:lint ci:installer:lint ci:shell:lint` passed in 0.51 s on the worktree. dprint and strict yamllint also passed on the touched files.
- Scratch `ci:taskfile:lint`: malformed YAML in the included `taskfiles/bat.yml` was rejected (exit 109).
- Scratch `ci:installer:lint`: an unexpected `(` in `installer/lib/detect-os.sh` was rejected (exit 201) even though the other installer scripts were valid.
- Scratch `ci:shell:lint`: ShellCheck reported SC2086 for an unquoted argument in `config/carapace/bridge/bash/.bashrc` (exit 201).
- Reverted the three scratch mutations, confirmed the copies matched the originals, and reran all three tasks successfully. The scratch probes did not use Git.
- `docket check` in the ticket checkout passed, with an unrelated dot-1d0 warning. Lefthook passed at commit, including the staged leak check and `ci:run`.

The coordinator rechecked `gh api repos/rpmessner/dotfiles/branches/master/protection` on 2026-12-22 at 14:48:52 -05:00: HTTP 404, `Branch not protected`. `gh api repos/rpmessner/dotfiles/rulesets` returned `[]`. No required check names to change. The build's own GitHub CLI is unauthenticated. No new install dependencies.

Final HEAD: `77789c7d86f1e4f96b375f255cf42b4762ea956b` (clean worktree). `closeout.py gate` ran in Herdr terminal `t6j1` and exited 0:

```sh
(cd ~/dev/dotfiles && nice -n 19 python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate dot-5ff --gate 'task --concurrency 4 ci:run' --gate 'task --concurrency 4 ci:hooks')
```

```text
check_gate dot-5ff: ok
gates chore/dot-5ff-local-ci: ok
```

`builds/dot-5ff/gates.json` records exit 0 for both commands in that order on this HEAD. Closeout doesn't print passing tests' stdout. In the same Herdr environment and worktree, Node v26.13.1 and the configured skills checkout's `pi/house-guard/test.ts` were present, so neither house-guard skip condition applied. Python 3.14.10, shfmt 3.14.1 and jq 1.8.2 were also present.

## Merge Danger

**Door:** Two-way. Revert the commit to restore hosted jobs.

**Blast Radius:** Checks. Git hooks and local gates replace the hosted jobs; installed dotfiles don't change.

## Review notes

- **Standards:** No findings. The Taskfile uses the existing parallel dependency pattern, leaves zsh formatting alone, and keeps the existing lefthook wiring. The diff passed `git diff --check`.
- **Spec:** No findings against the build brief. The committed tree has no workflows, `AGENTS.md` points to local checks, and the table names every hosted job. The ticket's lint-approval note was mistaken: the coordinator confirmed `lint-approval.py` scopes that rule to the docket repo; the standalone commit needed no approval and received no refusal.
- **Risk:** Low. The two new tasks load YAML or parse Bash without running the installer. The clean and broken-copy probes above show real exit-code propagation (proof level 4). The change removes the second spelling scanner rather than equating its dictionary with `typos`.
- **Not verified here:** GitHub's check list on the future PR (build does not publish), Homebrew bundle state, or the unchanged full-history gitleaks task. No browser or preview applies.
