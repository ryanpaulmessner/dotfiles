# dot-6el.11 — keep mise/asdf Neovim

Owner decision `dot-q-531405f3ae237529`: “let's just use mise/asdf nvim and don't worry about using the os-native one”. Kept `neovim nightly` and both install paths. No mise override, no system switch, nothing to revert.

Packaged Neovim loaded 70/70 pinned plugins and opened all 25 file types. No new health errors relative to nightly. Neither run had a clean health report. No failure identified a need for nightly.

`pacman -Q neovim` → `neovim 0.12.6-1`; `/usr/bin/nvim --version` → `NVIM v0.12.6`. `mise which nvim` → `~/.local/share/mise/installs/neovim/nightly/bin/nvim`, `NVIM v0.13.0-dev-2152+gf2f87f5fc5`. `mise ls neovim` selects `.tool-versions:1` (`neovim nightly`), installed via `taskfiles/mise.yml` (`mise install`). macOS asdf reads that same file for plugin selection and installation (`taskfiles/asdf.yml`). No Mac available.

## Scratch commands and output

From the worktree, before any binary selection change. Restored by commit, not Lazy sync. Copied repositories, no shared Git worktrees. Condensed reproduction of the final comparison (sample contents ranged from whitespace to one-line snippets):

```bash
nightly=$(mise which nvim)
sha256sum config/nvim/lazy-lock.json
mkdir -p .scratch/{config,data/nvim,state,cache,tmp,samples}
cp -a config/nvim .scratch/config/
cp -a ~/.local/share/nvim/lazy .scratch/data/nvim/
cp -rL ~/.local/share/nvim/site .scratch/data/nvim/
cd .scratch
cp config/nvim/lazy-lock.json pins.json
jq -r 'to_entries[] | [.key,.value.commit] | @tsv' pins.json |
while read -r name pin; do
  (cd "data/nvim/lazy/$name" && export HOME="$OLDPWD" GIT_TERMINAL_PROMPT=0
   if [ "$(git rev-parse HEAD)" != "$pin" ]; then git fetch -q origin "$pin" && git checkout -q --detach "$pin"; fi
   test "$(git rev-parse HEAD)" = "$pin" && git diff HEAD --exit-code --quiet) || exit 1
done
for f in samples/{example.{lua,vim,sh,c,cpp,ex,heex,erl,json,md,py,rb,sql,css,toml,ts,tsx,js,yaml,rs,go,html},CMakeLists.txt,Dockerfile,.gitconfig}; do echo ' ' > "$f"; done
echo '[core]' > samples/.gitconfig
echo 'print(42)' > samples/example.lua
echo 'print(42)' > samples/example.py
echo 'const a = 42;' > samples/example.ts
echo 'defmodule Test do end' > samples/example.ex
echo '# Title' > samples/example.md
echo '{}' > samples/example.json
echo 'puts 42' > samples/example.rb
echo 'SELECT 1;' > samples/example.sql
# Save Lua below as test.lua
for bin in /usr/bin/nvim "$nightly"; do
  bwrap --ro-bind / / --bind "$PWD" "$PWD" --unshare-net --dev /dev --proc /proc env -i HOME="$PWD" PATH=/usr/bin TERM=xterm-256color LANG=C.UTF-8 XDG_CONFIG_HOME="$PWD/config" XDG_DATA_HOME="$PWD/data" XDG_CACHE_HOME="$PWD/cache" XDG_STATE_HOME="$PWD/state" XDG_RUNTIME_DIR="$PWD/tmp" TMPDIR="$PWD/tmp" DOTFILES_NVIM_LOCKFILE="$PWD/pins.json" timeout 90 "$bin" --headless '+luafile test.lua'
  echo "$?"; rg '❌ ERROR' health
done
sha256sum pins.json config/nvim/lazy-lock.json ../config/nvim/lazy-lock.json
```

```lua
vim.api.nvim_create_autocmd('VimEnter',{once=true,callback=function() vim.schedule(function()
  local lazy=require('lazy')
  local plugins=require('lazy.core.config').plugins
  lazy.load({plugins=vim.tbl_keys(plugins),wait=true,force=true})
  vim.wait(500)
  for name in pairs(vim.json.decode(table.concat(vim.fn.readfile('pins.json')))) do
    assert(plugins[name] and plugins[name]._.loaded,name)
  end
  print(lazy.stats().loaded,lazy.stats().count,vim.v.errmsg)
  vim.v.errmsg=''
  local files=vim.fn.glob('samples/*',false,true)
  table.insert(files,'samples/.gitconfig')
  for _,name in ipairs(files) do
    vim.cmd.edit(name); vim.wait(100); print(name,vim.bo.filetype,vim.v.errmsg); vim.v.errmsg=''
  end
  vim.cmd.messages(); vim.cmd.checkhealth(); vim.wait(1500)
  vim.fn.writefile(vim.api.nvim_buf_get_lines(0,0,-1,false),'health')
  print(vim.v.errmsg); vim.cmd('qa!')
end) end})
```

- 10 copied HEADs differed initially. Post-run verification: `70 verified pin HEADs, clean tracked plugin files`. Scratch config/data/state/cache resolved under `.scratch` for both processes. Both exits 0, `loaded 70 / 70`, no missing pin. Lock SHA-256 before/after and both copies: `cab2ae69ae3629aa47ee1d42c5719ea70d0a27c0e21724fb112959083bf0a681`.
- Both: `after load: E716: Key not present in Dictionary: "collapsed"` in `v:errmsg` (consistent with vim-dadbod-ui/plugin/db_ui.vim:119 `silent! call remove`). No file-open error. Filetypes: `cmake dockerfile c cpp css erlang elixir go heex html javascript json lua markdown python ruby rust sh sql toml typescript typescriptreact vim yaml gitconfig`. Both attempted the JSONC parser download; sandbox blocked GitLab. No full parser/LSP, network service, graphical terminal or interactive editing verification.
- `:checkhealth`: 12 ERROR lines shared. clangd_extensions: clangd missing; copilot.lua: LSP unavailable; img-clip: unsupported OS; mason: registry absent; nvim-treesitter: site not in runtimepath; render-markdown: `sign.exclude - expected: nil, got: table`; Snacks: dashboard setup did not run, missing TeX and mmdc, no kitty graphics, input and select handlers not Snacks. Nightly alone added a 13th (terminal graphics) and `E28: No such highlight group name: healthLspCurBuf` after health. None indicated a higher Neovim minimum; packaged checks include `Using Neovim >= 0.11.2` and tree-sitter ABI 15 (required >=13). Offline, empty Mason state and minimal PATH by design. Scratch removed.

## Standards

Base `7fa905d1d7ea3aa2ff307075f6bbdf17e237d0ac`; `4d8ac48b1dfa66c12fdbb8423bb47b7a59fb5e80` commits the two supplied tickets. Hooks passed; docket valid with five existing stale go warnings. No plugin or lockfile edits.

## Spec

The owner's written answer supersedes the conditional switch. Only the two supplied tickets differ from base. No runtime edits.

## Risk

`git diff --exit-code 7fa905d -- config/nvim .tool-versions taskfiles` clean. Cannot infer macOS compatibility from Linux. Changing the shared pin alone would affect asdf too.

## Try it

Inside the checkout run `mise which nvim` and `nvim --version`. Verified the path ends in `installs/neovim/nightly/bin/nvim` and the version is `v0.13.0-dev-2152+gf2f87f5fc5`. `/usr/bin/nvim --version` separately reports 0.12.6. No migration needed.

`task ci:run` tail:

```text
Ran 23 tests in 6.565s

OK
✅ All CI checks passed
```
