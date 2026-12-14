## Summary

The Neovim plugin picks from the plugin research: 70 pinned plugins become 61.

```diff
-dressing.nvim            # Snacks now owns vim.ui.input and vim.ui.select
-vim-ripgrep              # <Space>rg (word and visual) now opens the Snacks picker; Ctrl-Q sends to quickfix
-copilot.lua              # the separate Copilot plugin
-vim-be-good, hardtime    # drills and motion nagging
-twilight, nvim-navic     # dimming and status-line breadcrumbs (tabs and sticky context stay)
-nvim-web-devicons        # mini.icons provides the shim LazyVim expects
-marksman source checkout # the Markdown extra already provides the server
-two key mappings for a Claude history command that no longer exists; a duplicate colorizer spec
~nvim-colorizer.lua       # norcalli's -> the maintained catgoose fork, pinned
 config/nvim/lazy-lock.json  # 60 pins byte-identical, 9 removed, 1 swapped
```

Kept: Markdown LSP, the Claude bridge, Avante with Ollama, Plenary. KEYBINDINGS.md drops the removed keys.

## Try it

After merge run `task nvim:restore` and reopen Neovim. In a project, `<Space>rg` on a word and on a visual selection opens Snacks with matches; Ctrl-Q sends them to quickfix. `:lua vim.ui.input({prompt='Test: '}, print)` shows the Snacks prompt. `#aa22cc` in a text file shows a swatch. Icons still appear in Oil, Trouble and the status line; no breadcrumbs.

## Evidence

- **Before:** 70 pins. **After:** scratch `Lazy! restore` under a disposable HOME exits 0 with a byte-identical lock and 61 plugin HEADs matching it.
- Headless runs on both the nightly and the packaged Neovim: empty startup error, 61 plugins loaded, 36 retained mappings present, removed mappings absent, both `<Space>rg` searches return the expected two matches, Ctrl-Q gives two quickfix entries, Snacks input and select callbacks fire, the colour swatch highlight exists, icon consumers get the same glyph from the shim.
- `task ci:run`: `✅ All CI checks passed` on the branch with master merged in.
- **Not verified:** an interactive session by eye (no screenshots: headless only); macOS. `:checkhealth` is not clean, with the same eight findings before and after (headless graphics, Python provider, a Markdown renderer option, missing TeX and mmdc); none comes from this change.

## Merge Danger

**Door:** two-way

**Blast Radius:** editor

Live Neovim keeps the removed plugins on disk until `task nvim:restore`. The live editor may rewrite `lazy-lock.json` in the main checkout on first launch; that file already shows as modified there today.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
