-- Omarchy: follow the system theme.
-- Every Omarchy theme ships a lazy.nvim spec (its colorscheme plugin plus LazyVim's
-- `colorscheme` option) at the path below. Load it when present; elsewhere this is
-- empty and tokyonight.lua keeps tokyonight-moon. Neovim reads it at startup, so a
-- theme switch applies to the next nvim.

local path = vim.fn.expand("~/.local/state/omarchy/current/theme/neovim.lua")
if vim.fn.filereadable(path) == 0 then
  return {}
end

local ok, spec = pcall(dofile, path)
if not ok or type(spec) ~= "table" then
  return {}
end

---@type LazySpec
return spec
