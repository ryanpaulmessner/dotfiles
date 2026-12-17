## Summary

The upgrade pass for the Neovim plugins: 43 of the 60 pins move forward, 17 were already current. No plugin is added or removed and no key mapping changes.

```diff
 config/nvim/lazy-lock.json               # 43 pins advanced (list in the report)
 config/nvim/lua/plugins/avante.lua
+  tag = "v0.3.1"                          # held here: later releases need two new plugins
~  Ollama: "local = true" -> the provider's own endpoint check (the old field is ignored now)
 config/nvim/lua/plugins/render-markdown.lua
-  pipe_table.filler, sign.exclude         # both options were removed upstream; signs in nofile buffers
                                           # are now off by the plugin's own default
```

**Held back on purpose:**
- Blink stays on stable 1.10.2. Version 2 needs a new plugin (`blink.lib`) and LazyVim still targets version 1.
- Avante stops at v0.3.1 (ten months newer than the old pin). v0.4 and later need `mega.cmdparse` and `mega.logging`.

## Try it

After merge run `task nvim:restore` and reopen Neovim. Avante v0.3.1 compiles its native part with Cargo on first install (Cargo is present on this machine), so the first restore takes longer. Then: open a Markdown file (headings and lists render with icons), type a word prefix and use Tab in the completion menu, check `:LspInfo` in a project, and with Ollama running try `:AvanteAsk`.

## Evidence

- **Before / after** under a scratch HOME on the mise Neovim: startup clean both times with 60 plugins; `:checkhealth` goes from 7 errors and 31 warnings to 5 and 31 (the Tree-sitter path error and the Markdown option error are gone; the rest are headless graphics, the Python provider, TeX and mmdc, as before).
- `Lazy! restore` exits 0 with a byte-identical lock; the lock check verifies 60 commits.
- Language servers attach: Elixir (elixirls), Lua (lua_ls), TypeScript (vtsls), Python (pyright, ruff), Markdown (marksman). Shell: none, because bash-language-server is not installed, same as before. The completion menu opens with items in all six.
- Avante builds its four native modules and generates the Ollama request for the configured model; against a local mock the endpoint check turns true.
- `task ci:run`: `✅ All CI checks passed`. The coordinator read the config diff and confirmed the new Avante pin contains the old one.
- **Not verified:** a cold install from nothing (plugin folders were seeded); a real Ollama answer; an interactive session by eye (no screenshots); macOS.

## Merge Danger

**Door:** two-way

**Blast Radius:** editor

43 plugins change at once on the next restore. Rolling back is reverting the lock and restoring again.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
