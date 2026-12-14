local spec = {
  "neovim/nvim-lspconfig",
  opts = {
    servers = {
      lua_ls = {
        settings = {
          Lua = {
            diagnostics = {
              -- Recognize the `vim` global
              globals = { "vim" },
            },
            workspace = {
              -- Make lua_ls aware of our custom type definitions
              library = {
                [vim.fn.expand("$HOME/.config/nvim/lua")] = true,
              },
            },
          },
        },
      },
      -- python = {
      --   -- Force Pyright to use your asdf Python
      --   pythonPath = "/Users/ryanmessner/.asdf/shims/python",
      --   analysis = {
      --     -- Add your site-packages path explicitly
      --     extraPaths = {
      --       "/Users/ryanmessner/.asdf/installs/python/3.14.0/lib/python3.14/site-packages",
      --     },
      --   },
      -- },
      clangd = {
        cmd = {
          "clangd",
          "--compile-commands-dir=build", -- Or use symlink
          "--background-index",
          "--clang-tidy",
          "--completion-style=detailed",
          "--header-insertion=iwyu",
        },
      },
      -- Zig Language Server
      zls = {},
      -- Elixir LSP configuration
      elixirls = {
        cmd = { vim.fn.expand("~/.local/share/nvim/mason/bin/elixir-ls") },
        settings = {
          elixirLS = {
            dialyzerEnabled = true,
            fetchDeps = false,
            enableTestLenses = true,
            suggestSpecs = true,
            signatureAfterComplete = true,
          },
        },
      },
    },
  },
}

for _, server in ipairs(require("config.lsp").excluded_servers) do
  spec.opts.servers[server] = false
end

return spec
