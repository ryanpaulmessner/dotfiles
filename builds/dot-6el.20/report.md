# dot-6el.20 round 2 — ready

Merged `origin/master` (`16e10d002aed2370fd4f0031a2f3f53bd8bf986e`) into `refactor/dot-6el.20-drop-nvim-extras` at `d09636ef8507a93d69bc1596909fb70b8b1c221a`. No conflicts. Verified master’s lock minus only `cmake-tools.nvim` (0 additions, 1 deletion). Copied `tickets/dot-6el.md` from main and checked with `cmp`. No changes to master’s keybindings or plugin removals.

## Try it / final checks

From the worktree, `RESTORE=1 bash /tmp/tmp.meViKnWZR1/run.sh 0` then `RESTORE=1 bash /tmp/tmp.meViKnWZR1/run.sh 1`. Both ran the disposable-lock restore sequence and `scripts/nvim-check-lock.lua` with isolated HOME/XDG and merged worktree config. `old=0` has none of the dropped receipts; `old=1` has all five synthetic Mason receipts. Counts below refer to ruby_lsp, solargraph, rubocop, neocmake and copilot, checked immediately and after deferred setup.

```
Verified 60 Neovim plugin commits
startup extras=14 Erlang=yes messages=empty errmsg=empty
test.rb ruby old=0 excluded=5 enabled=0 attached=0 elixirls=configured messages=empty
CMakeLists.txt cmake old=0 excluded=5 enabled=0 attached=0 elixirls=configured messages=empty
test.ex elixir old=0 excluded=5 enabled=0 attached=0 elixirls=configured messages=empty
Verified 60 Neovim plugin commits
startup extras=14 Erlang=yes messages=empty errmsg=empty
test.rb ruby old=1 excluded=5 enabled=0 attached=0 elixirls=configured messages=empty
CMakeLists.txt cmake old=1 excluded=5 enabled=0 attached=0 elixirls=configured messages=empty
test.ex elixir old=1 excluded=5 enabled=0 attached=0 elixirls=configured messages=empty
```

Also asserted `copilot.lua` and CMake Tools absent, Avante on Ollama, ElixirLS command and Mason request present (not a live ElixirLS session). No new findings. `git diff --check origin/master...HEAD` clean. Main checkout `docket check` valid with existing stale go warnings. Commit hook CI passed but printed an unattributed `Error in command line:` from its non-failing lint pipeline; explicit post-merge `task ci:run` pointing XDG at the scratch config passed without this diagnostic: 8/7/7/3/8/16/14/23 tests OK, `✅ All CI checks passed`, exit 0.

No tracked work left, pre-existing untracked `.pi/` untouched. No hc terminals started. No push. Publication and ticket closure remain with coordinator.
