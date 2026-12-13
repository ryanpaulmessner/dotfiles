local present, lualine = pcall(require, "lualine")

if not present then
  return
end

local stl_escape = function(str)
  if type(str) ~= "string" then
    return str
  end
  return str:gsub("%%", "%%%%")
end

local M = {}

M.setup = function()
  -- Preserve the house Moon styling; other schemes own their highlights.
  local moon = vim.g.colors_name == "tokyonight-moon"
  local colors = moon and require("tokyonight.colors").setup({ style = "moon" })
  local gap = moon and { fg = colors.bg_statusline, bg = colors.bg_statusline } or "StatusLine"
  local active = moon and { bg = colors.bg_highlight, fg = colors.fg } or "WinBar"
  local inactive = moon and { fg = colors.bg_highlight } or "WinBarNC"
  local error_color = moon and { bg = colors.red, fg = "#f3f3f3" } or "DiagnosticError"
  local warn_color = moon and { bg = colors.orange, fg = "#f3f3f3" } or "DiagnosticWarn"
  local accent = moon and { fg = "#ff9e64" } or "Special"

  local empty = require("lualine.component"):extend()
  function empty:draw(default_highlight)
    self.status = ""
    self.applied_separator = ""
    self:apply_highlights(default_highlight)
    self:apply_section_separators()
    return self.status
  end

  -- Put proper separators and gaps between components in sections
  local function process_sections(sections)
    for name, section in pairs(sections) do
      local left = name:sub(9, 10) < "x"

      for pos = 1, name ~= "lualine_z" and #section or #section - 1 do
        table.insert(section, pos * 2, { empty, color = gap })
      end

      for id, comp in ipairs(section) do
        if type(comp) ~= "table" then
          comp = { comp }
          section[id] = comp
        end
        comp.separator = left and { right = "" } or { left = "" }
      end
    end

    return sections
  end

  local function search_result()
    if vim.v.hlsearch == 0 then
      return ""
    end

    local last_search = vim.fn.getreg("/")

    if not last_search or last_search == "" then
      return ""
    end

    local searchcount = vim.fn.searchcount({ maxcount = 9999 })

    return stl_escape(last_search) .. "(" .. searchcount.current .. "/" .. searchcount.total .. ")"
  end

  local function modified()
    if vim.bo.modified then
      return "+"
    elseif vim.bo.modifiable == false or vim.bo.readonly == true then
      return "-"
    end
    return ""
  end

  local function location()
    local line = vim.fn.line(".")
    local col = vim.fn.virtcol(".")
    return string.format(" %d,  %d", line, col)
  end

  local function is_recording()
    local name = vim.api.nvim_call_function("reg_recording", {})
    return name ~= ""
  end

  local function get_recording_name()
    return "⏺️ Rec @" .. vim.api.nvim_call_function("reg_recording", {})
  end

  local winbar = {
    lualine_a = {
      {
        "filetype",
        colored = true, -- Displays filetype icon in color if set to true
        icon_only = true, -- Display only an icon for filetype
        icon = { align = "right" }, -- Display filetype icon on the right hand side
        color = active,
        padding = { left = 1, right = 0 },
        -- icon =    {'X', align='right'}
        -- Icon string ^ in table is ignored in filetype component
      },
      {
        "filename",
        separator = { right = "" },
        padding = { left = 0, right = 1 },
        color = active,
      },
    },
    lualine_b = {
      {
        "navic",
        color_correction = "static",
        navic_opts = nil,
        separator = { right = " " },
      },
    },
    lualine_c = {},
    lualine_x = {
      -- show available plugin updates
      {
        require("lazy.status").updates,
        cond = require("lazy.status").has_updates,
        color = accent,
      },
    },
    lualine_y = {},
    lualine_z = {},
  }

  ---@module "lualine"
  lualine.setup({
    winbar = winbar,
    inactive_winbar = {
      lualine_a = {
        {
          "filetype",
          colored = false, -- Displays filetype icon in color if set to true
          icon_only = true, -- Display only an icon for filetype
          icon = { align = "right" }, -- Display filetype icon on the right hand side
          padding = { left = 1, right = 0 },
          color = inactive,
        },
        {
          "filename",
          separator = { right = "" },
          padding = { left = 0, right = 1 },
          color = inactive,
        },
      },
    },
    options = {
      theme = moon and "tokyonight-moon" or "auto",
      component_separators = "",
      section_separators = { left = "", right = "" },
    },
    sections = process_sections({
      lualine_a = {
        {
          "mode",
          fmt = function(str)
            return str:sub(1, 1)
          end,
        },
      },
      lualine_b = {
        "branch",
        "diff",
        {
          "diagnostics",
          source = { "nvim" },
          sections = { "error" },
          diagnostics_color = { error = error_color },
        },
        {
          "diagnostics",
          source = { "nvim" },
          sections = { "warn" },
          diagnostics_color = { warn = warn_color },
        },
        { "filename", file_status = false, path = 1 },
        { modified, color = error_color },
        {
          "%w",
          cond = function()
            return vim.wo.previewwindow
          end,
        },
        {
          "%r",
          cond = function()
            return vim.bo.readonly
          end,
        },
        {
          "%q",
          cond = function()
            return vim.bo.buftype == "quickfix"
          end,
        },
      },
      lualine_c = {},
      lualine_x = {
        {
          get_recording_name,
          cond = is_recording,
          color = accent,
        },
      },
      lualine_y = { search_result, "filetype" },
      lualine_z = { location, "%p%%/%L" },
    }),
    inactive_sections = {
      lualine_c = { "%f %y %m" },
      lualine_x = {},
    },
  })
end

return M
