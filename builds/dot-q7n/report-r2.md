# dot-q7n follow-up — bootstrap preserves all 70 pins

Branch `fix/dot-q7n-lazy-lock`, base `109789d2`. No push or PR. No lockfile changes.

- `41dc86c` adds `task nvim:restore` and calls it from both `dot:install` and `dot:sync` after tool installation. `setup.sh` delegates to `task install`; neither path previously bootstrapped plugins. `AGENTS.md` now names the task. The explicit upgrade command `task nvim:sync` is unchanged.
- `78c8bbe` replaces the deprecated diagnostic float option with its equivalent `on_jump` callback.

## How it works

The task skips a config not linked to this checkout, refuses a locally changed lock, and gives Lazy a disposable copy via `DOTFILES_NVIM_LOCKFILE` in `config/nvim/lua/config/lazy.lua`. After bootstrap discovers all dependencies, the task refreshes the copy from the untouched tracked file and runs `Lazy! restore`. `scripts/nvim-check-lock.lua` checks each actual Git HEAD against the tracked file and exits nonzero for missing or mismatched checkouts. The temp file is removed on exit. Direct cold launches outside the task still use Lazy's normal behavior.

## Evidence

- Ran the formatted final `task nvim:restore` twice from separate empty HOME, TMPDIR and all four XDG trees under `.scratch`, each linked to the worktree config. Both exited 0 with `Verified 70 Neovim plugin commits`. Independent Python checks ran `git rev-parse HEAD` in all 70 repos against `git show HEAD:config/nvim/lazy-lock.json`: 70/70 twice; `cmp` byte-identical twice. Subsequent headless starts printed empty `vim.v.errmsg` with no warning. A negative verifier run against empty plugin data exited 1.
- `task --dry install` and `task --dry sync` both included the restore task. Did not run full machine provisioning. `task ci:run` and both commit hooks passed. Scratch removed; only the pre-existing untracked `.pi/` remains.
- Pin verification does not certify native builds or Mason packages. As before, cold bootstrap logged an Avante `make` failure and Mason installs interrupted on headless exit. These do not affect the 70 Git comparisons.

## Findings from `-V15` and the installed nightly runtime

- E716 on first file read: `config/nvim/lua/plugins/dadbod.lua:9` and the SQL extra in `config/nvim/lazyvim.json:14` bring in vim-dadbod-ui. Its `plugin/db_ui.vim:48,55,118,119` uses `silent! call remove` on missing `expanded` and `collapsed` icon keys. Suppressed upstream, not a Lua parsing failure. No change.
- E31 on Markdown: `config/nvim/lazyvim.json:11` enables the Markdown extra; `config/nvim/lua/plugins/render-markdown.lua:6` lazy-loads on Markdown. During repeated FileType processing, Neovim's `ftplugin/markdown.vim:37` and `ftplugin/markdown.lua:17` both register removal of `[[` and `]]`; the latter's silent buffer unmaps find no mapping. No local failing unmap identified. No change.
- `config/nvim/lua/config/options.lua:165` set `jump.float = true`. Neovim's `vim/diagnostic/_config.lua:118–133` deprecates this and converts it to `on_jump`. Matched that conversion in one callback; probed the configured callback and confirmed the target buffer, cursor scope and `focus=false`. No deprecation on either final start.

After merge, try `task nvim:restore` with the checkout linked and a clean lock. Expect `Verified 70 Neovim plugin commits` and no lock diff. Jump between diagnostics and confirm the float doesn't take focus. Check Avante and let Mason finish interactively before relying on its tools.
