-- Override LazyVim's lang.markdown extra to disable prosemd-lsp
-- prosemd-lsp provides prose linting but has no configuration options
-- and gives annoying serial comma and m-dash warnings with no way to disable them
return {
  -- Explicitly disable prosemd-lsp from LazyVim's markdown extra
  {
    "neovim/nvim-lspconfig",
    opts = {
      servers = {
        prosemd_lsp = {
          -- Disable entirely
          mason = false,
          enabled = false,
        },
      },
    },
  },
}
