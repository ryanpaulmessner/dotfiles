## Summary

Drops the three Neovim language extras the owner picked: Ruby, CMake and the native Copilot extra.

```diff
 config/nvim/lazyvim.json
-  extras: ai.copilot-native, lang.cmake, lang.ruby        # 14 extras remain, Erlang included
 config/nvim/lua/plugins/lspconfig.lua
-  ruby_lsp and solargraph settings
 config/nvim/lua/plugins/conform.lua, nvim-lint.lua
-  rubocop, erb_format, erb_lint for Ruby and ERB files
 config/nvim/lua/config/lsp.lua
+  excluded_servers = ruby_lsp, solargraph, rubocop, neocmake, copilot
+    # servers still installed by Mason from the old extras are not started
 config/nvim/lazy-lock.json
-  cmake-tools.nvim                                          # the only pin change
```

Kept: Avante with Ollama, vim-rubygems, vim-ragtag, clangd, ElixirLS. No tool is uninstalled.

## Try it

After merge run `task nvim:restore`, then open a `.rb` file and a `CMakeLists.txt`: syntax colour, no language server attached (`:LspInfo`), no error on open or save. Open an `.ex` file: ElixirLS as before.

## Evidence

- **Before** (extras removed but nothing else): opening a Ruby file printed `Error running rubocop: ENOENT`, and with the old Mason packages present the five servers were still enabled.
  **After**, two scratch HOMEs (one clean, one with the five old Mason receipts), after merging master:

```
Verified 60 Neovim plugin commits
startup extras=14 Erlang=yes messages=empty errmsg=empty
test.rb ruby old=1 excluded=5 enabled=0 attached=0 elixirls=configured messages=empty
CMakeLists.txt cmake old=1 excluded=5 enabled=0 attached=0 elixirls=configured messages=empty
test.ex elixir old=1 excluded=5 enabled=0 attached=0 elixirls=configured messages=empty
```

- The lock equals master's minus one line. `task ci:run`: `✅ All CI checks passed`. The coordinator read the diff.
- **Not verified:** an interactive session by eye (headless only, no screenshots); a live ElixirLS session (configuration asserted, server not started); macOS.

## Merge Danger

**Door:** two-way

**Blast Radius:** editor

Ruby and ERB files lose formatting, linting and language-server features in Neovim.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
