-- Lazy can exit successfully even when Git failed to check out a pin.
local pins = vim.json.decode(table.concat(vim.fn.readfile 'config/nvim/lazy-lock.json', '\n'))
local root = vim.fn.stdpath 'data' .. '/lazy/'
local failed = false
for name, pin in pairs(pins) do
  local head = vim.fn.systemlist({ 'git', '-C', root .. name, 'rev-parse', 'HEAD' })[1]
  if vim.v.shell_error ~= 0 or head ~= pin.commit then
    print(name .. ': expected ' .. pin.commit .. ', got ' .. tostring(head))
    failed = true
  end
end
if failed then
  vim.cmd 'cquit'
end
print('Verified ' .. vim.tbl_count(pins) .. ' Neovim plugin commits')
