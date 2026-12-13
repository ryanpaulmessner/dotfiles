-- Let LazyVim apply one colorscheme after plugin setup. Omarchy stages a new
-- plugin spec on each switch, so reopen Neovim to pick up the new plugin too.
local fallback = { "LazyVim/LazyVim", opts = { colorscheme = "tokyonight-moon" } }
if vim.fn.isdirectory("/usr/share/omarchy") == 0 then
  return fallback
end

local theme = vim.fn.expand("~/.local/state/omarchy/current/theme")
if vim.fn.isdirectory(theme) == 0 then
  -- Older Omarchy releases kept the current theme under config.
  theme = vim.fn.expand("~/.config/omarchy/current/theme")
end

local ok, spec = pcall(dofile, theme .. "/neovim.lua")
if not ok or type(spec) ~= "table" then
  return fallback
end

-- A theme's LazyVim options take precedence over the house default.
return { fallback, spec }
