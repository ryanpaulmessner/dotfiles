-- status line + winbar

---@type LazySpec
return {
  "nvim-lualine/lualine.nvim",
  event = { "BufReadPost", "BufNewFile" },
  dependencies = {
    "nvim-mini/mini.icons",
  },
  config = function()
    require("plugins.lualine.setup").setup()
  end,
}
