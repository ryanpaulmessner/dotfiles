# dot-6el.15 — Neovim plugin cuts

Branch `refactor/dot-6el.15-nvim-removals`, base `7fa905d1d7ea3aa2ff307075f6bbdf17e237d0ac`. Local only. Both commits passed hooks:

- `98f384b99f3b2491efbec1ca06e9609e5df55e2f` supplied tickets
- `baa0be5b38f91330f2140c1d5526018ddf858d62` plugin specs, keys, docs and matching lock

## Review against base

**Standards:** `git diff 7fa905d...HEAD --check` clean. Only supplied tickets, Neovim and KEYBINDINGS.md changed. `docket check`: valid, no errors, five unrelated stale go-mark warnings. No live links changed.

**Spec:** 70 → 61 pins. Removed the redundant Marksman source checkout, Dressing, vim-ripgrep, copilot.lua, VimBeGood, Hardtime, Twilight, Navic (including winbar component) and nvim-web-devicons. Removed broken Claude history keys and unused duplicate Colorizer spec. Switched to catgoose/nvim-colorizer.lua at `72a05f62c52241bc7441c820eb53946f92b2e6a4`. Compared raw lock lines: 60 byte-identical pins. Kept Markdown LSP, native Copilot, Claude bridge, Ollama Avante, Plenary, tabs and sticky context. Snacks now handles prompts and Space rg; mini.icons supplies the LazyVim devicons shim.

**Risk and tests:** Used disposable HOME and XDG config/data/state/cache inside the worktree. Copied config and seeded data from existing installs. First restore lacked nine historical Git trees; fetched those exact SHAs into scratch, removed surplus plugin directories from the test root and reran `Lazy! restore`. Exit 0, byte-identical lock, 61 Git HEADs matched. Scratch removed before final CI (linters otherwise scanned copied dependencies).

- Nightly and packaged `/usr/bin/nvim` scripted headless runs: `start ""`, `loaded 61`, `mapped 36`, `PASS`. Checked non-filetype-specific Claude, Avante, Oil, Trouble, Diffview and Portal maps plus absence of ah/aH/th/vg. Sent actual Space rg keys after UIEnter: `search "alpaca" 2`, `search "alpaca sunset" 2` (visual), one hidden file. Ctrl-Q: `quickfix 2`. Snacks prompt callbacks: `input ok`, `select first`.
- Text file `#aa22cc` produced `colorizer_mb_aa22cc`; Lazy buffer excluded. Oil, Trouble, Avante, Markdown, Lualine and devicons shim returned the same Lua glyph as mini.icons.
- Full `:checkhealth` reached 100% after UIEnter; OK for Snacks input/select and Avante icons. Not a clean health report: graphics/Kitty unavailable headless, Python provider issue, Tree-sitter site runtimepath, existing Markdown `sign.exclude` setting, absent TeX and mmdc, Snacks notifier not ready. Forced loading also warned about existing Conform format_on_save; `v:errmsg` after loading Dadbod UI can contain E716 from its `silent!` removal of absent `collapsed`. Plain headless startup had empty `v:errmsg`. These settings/plugins weren't upgraded or repaired here.
- No macOS, live theme or interactive terminal rendering checks, AI service requests or end-to-end server tests. No scratch windows opened.

`task ci:run` exit 0, tail:

```text
Ran 23 tests in 8.096s

OK
✅ All CI checks passed
```

## Try it

After integration, from the clean linked checkout run `task nvim:restore` and reopen Neovim. In a project, Space rg on a word and on a visual phrase should open Snacks with matching results. Ctrl-Q sends them to quickfix. Try `:lua vim.ui.input({prompt='Test: '}, print)` and `:lua vim.ui.select({'one','two'}, {}, print)`. Check `#aa22cc` in plain text and icons in Oil, Trouble, status line, Avante and a fenced Markdown block. Tabs and sticky context should remain without breadcrumbs.
