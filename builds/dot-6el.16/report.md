# dot-6el.16 — Neovim upgrade pass

Local commit `f41821fc398441a68b1ba7d04929aa1a83aa39f4` on `chore/dot-6el.16-nvim-upgrade-pass`, reviewed against `0a1ecf5bbdc802f64a4d6527ab8229d56373d312`. 43 pins advanced, 17 already current, 60 total. No additions, removals, branch or keymap edits. No push or Herdr test terminals. Tracked tree clean, pre-existing `.pi/` untouched. Coordinator owns publication and closure.

## Standards — ready

Only `config/nvim/lazy-lock.json`, `config/nvim/lua/plugins/avante.lua` and `config/nvim/lua/plugins/render-markdown.lua` changed. Diff check, formatting, secret scan and hooks passed. No findings. Only scratch HOME/XDG and disposable lock used for Neovim (including CI via a PATH wrapper). No live editor or main config edits.

## Spec — ready

- **Avante:** main failed sourcing `commands.lua` without `mega.cmdparse`. v0.4.0 through v0.5.0 include that dependency and require `mega.logging` too. Coordinator confirmed v0.3.1, the latest compatible release. Pinned the tag in the spec so updates cannot bypass the ceiling. Its Ollama module disables `is_env_set` by default even with the old `local` field. Switched to the module's documented endpoint probe via lazy callback. Kept endpoint, model and options. v0.3.1 `make` builds from source: needs Cargo/Rust, not the old prebuilt path. Initial empty scratch rustup had no default; using the installed stable toolchain directly, make exited 0 and all four native modules loaded. Newer main's wrap deprecation does not apply at this tag. No custom Dressing, RAG or ACP configuration to migrate.
- **Blink:** v2 main failed `require('blink.cmp')` because `saghen/blink.lib` is required. Coordinator confirmed v1.10.2 under the existing `1.*` constraint. Revisit when adding blink.lib is approved and LazyVim's default stable spec/build supports v2, then migrate options/build per UPGRADE.md. No pin stayed old due to failure.
- **Markdown:** validation on new code rejected both `pipe_table.filler` (highlight removed) and already-invalid `sign.exclude`. Removed both; upstream `overrides.buftype.nofile.sign.enabled=false` preserves nofile behavior. Validation now `{}`.
- **Other compatibility checks:** Surround's existing `*` selects v4.0.5 rather than unreleased main; setup remains callable though optional. LazyVim 16's refactoring extra is absent. SchemaStore returns independent copies. Removed Catppuccin options and dropped LSP names aren't set here. Gitsigns changed show/diff semantics but LazyVim's `diffthis` still resolves. New minimum versions for Gitsigns, mini modules, Oil and Avante are met by the tested nightly. mini.ai reference-region behavior, Claude auto terminal preference (rex/Ghostty first), and parser/query changes including C#, Faust, Hurl, Jinja and dropped Cylc are upstream defaults, no local overrides required. No manual pane/gesture or non-target parser checks. All 60 plugins force-loaded, both ClaudeCode and AvanteAsk commands registered.
- **Gruvbox:** `omarchy-theme.lua` loads the active theme's `neovim.lua`; `/usr/share/omarchy/themes/gruvbox/neovim.lua` declares `ellisonleao/gruvbox.nvim`. This could explain the installed plugin if that theme was previously selected. Current theme didn't name it. No evidence of the historical selection.

## Risk — ready with environment limits

Scratch `/tmp/tmp.moRUyxnmNU`, mise `v0.13.0-dev-2152+gf2f87f5fc5`. Copied config, seeded plugin repos, parsers and Mason data. Verified old 60 Git HEADs before baseline. Fetched upstream, used default tips except the three release constraints above. Exercised `Lazy! restore` with stable lazy.nvim and old Flash checked out, remaining repos preseeded at targets. Exit 0, disposable lock byte-identical; `scripts/nvim-check-lock.lua` verified 60 commits. Not a cold install. Empty startup before and after: 60 plugins, empty messages and `v:errmsg`, including after UIEnter on the new version.

Opened scratch project files and checked attached clients and Blink insert-mode menu/items after typing a probe prefix. All six menus visible with empty messages:

| File | Clients | Items |
| --- | --- | ---: |
| test.ex | elixirls, tailwindcss | 1 |
| test.lua | lua_ls, stylua | 1 |
| test.ts | vtsls, tailwindcss | 2 |
| test.py | pyright, ruff | 1 |
| test.md | marksman | 1 |
| test.sh | none: bashls not enabled and bash-language-server absent | 1 |

Markdown had five renderer extmarks. Completion includes buffer sources, not a claim of LSP completions everywhere. Initial Blink binary download succeeded. Silent `v:errmsg` on file opening reproduced on old pins too (Lua Dadbod `E716 collapsed`, Markdown `E31`); not on empty startup. `:checkhealth` 7 errors/31 warnings → 5/31. Tree-sitter runtimepath and sign.exclude errors gone. Remaining errors: two headless graphics checks, Python provider, missing TeX and mmdc. Same 14 mapping overlap warnings; remaining warnings include nightly age, pack/site state, optional hosts, missing parsers/tools and disabled/headless UI. No new error categories.

Avante generated `http://127.0.0.1:11434/api/chat` with `qwen2.5-coder:1.5b`, temperature 0.7 and context 8192. Real endpoint check false; changing the in-memory endpoint to a temporary local mock produced GET `/api/tags` 200 and `is_env_set=true`. No inference, existing chat migration, macOS or live UI verified. No unresolved Critical/Important review findings. Owner follow-ups if desired: shell LSP provisioning, Avante dependencies and Blink v2.

## Final gate

`git diff 0a1ecf5...HEAD --check` clean. Main `docket check` valid, five unrelated stale go warnings. Post-review `task ci:run` exit 0 (6/9/7/7/3/8/24/16/23 tests):

```text
Ran 23 tests in 20.804s
OK
✅ All CI checks passed
Verified 60 Neovim plugin commits
```

## Try it

After integration, with Rust/Cargo available, run `task nvim:restore` from the clean linked checkout, then reopen Neovim. Open a Markdown file with headings and lists, look for rendered icons, type a prefix of another word and try Tab/Shift-Tab. Check `:LspInfo` in a project. With Ollama running and `qwen2.5-coder:1.5b` installed, run `:AvanteAsk` and try a short prompt. No browser app, preview, database or recording applies.

## Pin changes (old → new)

```text
LazyVim 28db03f95 → 855de2264
SchemaStore.nvim 157fa3f37 → fedd44cc5
avante.nvim ca95e0386 → 3d88bd215
blink.cmp b19413d21 → 78336bc89
catppuccin 384f304c8 → edefef779
clangd_extensions.nvim c9f219006 → 78c2ecd65
claudecode.nvim 1552086eb → 15e37a55c
conform.nvim cde4da5c1 → d016443b1
flash.nvim fcea7ff88 → 5f0f270fd
friendly-snippets 6cd7280ad → 7a1c9f789
gitsigns.nvim 7c4faa354 → 18afa45c4
grug-far.nvim dc4684e16 → 91b7e58b6
img-clip.nvim e7e29f0d0 → 99848daf8
lazy.nvim 85c7ff371 → 306a05526
lazydev.nvim 5231c62aa → ff2cbcba4
lualine.nvim 3946f0122 → 221ce6b2d
luvit-meta 0ea4ff636 → 7edcd52ac
mason-lspconfig.nvim b1d9a914b → 761d376b5
mason.nvim 57e5a8add → 2a6940af8
mini.ai 4b0a62073 → 813d10a43
mini.icons 5b9076dae → 5d58117d1
mini.pairs b7fde3719 → e33226185
nui.nvim de740991c → 10fc36183
nvim-lint 606b823a5 → 232133d6a
nvim-lspconfig d4f77e7a9 → 6b6f65de4
nvim-surround fcfa7e023 → 2e93e154d
nvim-treesitter c682a239a → 194492ac6
nvim-treesitter-context 9a8e39993 → 67f432e59
nvim-treesitter-textobjects 4e91b5d03 → 5c7b02637
nvim-ts-autotag 8e1c0a389 → dbecc3dac
oil.nvim 7e1cd7703 → 4111fbea7
plenary.nvim b9fd5226c → 74b06c6c7
render-markdown.nvim 6e0e8902d → d0eec7553
snacks.nvim 836e07336 → c3c86b1f7
tokyonight.nvim 5da1b76e6 → d22bc9dfa
trouble.nvim bd67efe40 → 2013559c7
ts-comments.nvim 123a9fb12 → a59d60922
venv-selector.nvim 42e8faadf → cc4bb3975
vim-dadbod e95afed23 → 6d1d41da4
vim-dadbod-completion a8dac0b3c → 8c65c6b02
vim-dadbod-ui 236179fd6 → 0295f0360
vim-eunuch e86bb794a → 929490937
vim-fugitive 61b51c09b → 3b753cf8c
```
