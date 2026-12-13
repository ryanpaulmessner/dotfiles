# dot-q7n — cold restore rewrites valid pins

**Not fixed; no commit.** Branch `fix/dot-q7n-lazy-lock`, base `109789d2e7d2481f05e018c75648bd273ab770eb`. No missing commits reproduced. Changing pins would mask dependency discovery during bootstrap, not fix it. No update required a config change, so I left both files alone. Recommend rescoping the ticket to preserve the original lock across bootstrap (installer or config), with an exact HEAD comparison against the pre-launch file. Do not publish a lock refresh.

## Evidence

- Neovim 0.13.0-dev-2152+gf2f87f5fc5, lazy.nvim 11.17.5. Two separate empty HOME and four-XDG-directory sets under the worktree's `.scratch`, config symlinked to worktree. Saved the original lock before each `nvim --headless '+Lazy! restore' +qa`. Both exited 0, no failed Git checkout, but both rewrote the same 16 pins and left those HEADs different from the original. Never use the post-run lock alone as the oracle.
- Third empty run traced User events. First LazyInstallPre: 70 original pins; second LazyInstallPre: 21 missing (including nvim-lint); before LazyRestore: all 70 present, 16 changed. `lazy/core/loader.lua` installs in rounds as imported specs become available; `lazy/manage/init.lua` calls `lazy.manage.lock.update()` after installation. `lazy/manage/lock.lua` drops entries not yet installed and not disabled/ignored. The explicit restore reads the already changed pins. Reinjecting the original lock into `lazy.manage.lock.lock` just before restore in this diagnostic run yielded 70/70 original HEADs. This was a probe, not a proposed private-API dependency.
- Verified workaround twice: save `config/nvim/lazy-lock.json` outside the config before first launch, allow bootstrap to finish, copy the saved file back, then run `nvim --headless '+Lazy! restore' +qa` again. Both runs exited 0, 70/70 HEADs equal to the saved pins, file byte-identical. All ten ticket pins were ancestors of their advertised remote branches. Only copilot.lua failed that ancestry check across all 70, but checked out successfully on every run. Branch ancestry is not checkout availability.
- Other drift: SchemaStore.nvim, catppuccin, clangd_extensions.nvim, cmake-tools.nvim, friendly-snippets, gitsigns.nvim, grug-far.nvim, mini.ai, mini.icons, mini.pairs, nvim-treesitter-context, venv-selector.nvim.

## Ticket pins (original → final; abbreviated; temporary cold HEAD where different)

| Plugin | Before | After | Cold drift |
|---|---|---|---|
| conform.nvim | cde4da5c1083 | cde4da5c1083 | — |
| lazydev.nvim | 5231c62aa83c | 5231c62aa83c | — |
| lualine.nvim | 3946f0122255 | 3946f0122255 | — |
| nui.nvim | de740991c124 | de740991c124 | — |
| nvim-lint | 606b823a57b0 | 606b823a57b0 | 6bf29b9dbdad |
| nvim-treesitter | c682a239a940 | c682a239a940 | — |
| nvim-treesitter-textobjects | 4e91b5d03943 | 4e91b5d03943 | 5c7b0263797d |
| nvim-ts-autotag | 8e1c0a389f20 | 8e1c0a389f20 | d7220b55e16e |
| plenary.nvim | b9fd5226c2f7 | b9fd5226c2f7 | — |
| ts-comments.nvim | 123a9fb12e72 | 123a9fb12e72 | a59d60922134 |

## Checks and risks

- `task ci:run` exited 0. Scratch removed; no tracked diff, only pre-existing untracked `.pi/`. No plugin updates, hence no changelog migration; nvim-treesitter and textobjects already use `main`, not `master`.
- Restored startup `vim.v.errmsg` empty; messages warned `opts.jump.float is deprecated`. `:checkhealth lazy` all OK: git 2.56.1, no other package managers or packer_compiled, no plugins require LuaRocks, luarocks 3.13.0 and Lua 5.1.5 OK.
- 42 parser shared objects under isolated data; Lua, Vim, Vimdoc, query, Markdown and Markdown inline all loaded. `config/nvim/init.lua` and `README.md` opened without thrown errors and each parsed one tree, but after clearing `vim.v.errmsg` before each edit it recorded E716 (missing `collapsed`) and E31 (no such mapping), respectively. Not claiming clean file opens.
- Cold Avante build reported `make: *** [Makefile:46: luajit] Error 1` downloading v0.0.27. Headless exit interrupted automatic Mason installs (cmakelang, erb-formatter, erb-lint, markdown-toc, markdownlint-cli2, sqlfluff). Git checkout success does not establish native build or tool availability.
- Ryan: after a future bootstrap fix, try a disposable cold profile, compare all HEADs and lock bytes before a second launch, let Mason finish, check Avante, Lua folding/textobjects, Markdown rendering and `:messages`. No live editor changes made.
