# dot-6el.7 — tmux fallback

Branch `refactor/dot-6el.7-tmux-trim`, base `7fa905d1d7ea3aa2ff307075f6bbdf17e237d0ac`. No push or deployment. Commits, oldest first:

- `8f67f85` parent epic and ticket (parent supplied by coordinator)
- `99dc46e` guarded TPM startup and explicit clipboard bindings, tested before dropping Yank
- `2ce3fd3` trim config, remove the plugin-only shell PATH fragment and fix TPM updates
- `63d02f8` README, key reference and roadmap

## Standards

Reviewed `git diff 7fa905d...HEAD` (8 files, +200/-348). No new dependencies or machine-specific user paths. All four commits passed hooks. One initial CI rejection came from dprint scanning third-party YAML in scratch copies; removed those copies and reran normally. `git diff --check` clean. `docket check`: `valid:true`, no errors, five existing stale go warnings. Only the pre-existing untracked `.pi/` remains.

## Spec

Kept terminal features, shell and local overrides, both prefixes and pass-through, smart navigation script, pane controls, window tree, Tab and reload, vi selection, mouse and native clipboard, terminal palette, session, windows and clock. Airmux, editor and independent shell integrations unchanged. TPM loads only if installed; tmux-ff handles P and Alt+uppercase P, Extrakto uses F. Update now passes `all`.

Removed sensible, online status, sessionist, copycat, yank, prefix highlight, better mouse mode, mode indicator, open-nvim, thumbs and battery, their settings/status tokens and the extra PATH entry. Removed startup cloning, hub, five-second refresh, redundant zoom and clear bindings, edit split, reorder shortcuts, S session picker and Windows clipboard branch.

`rg` for removed plugins and status options found no active references. **Integration dependency:** the sole non-history match on this branch is `docs/clipboard-integration-test.md:61` (WSL guide). Verified dot-6el.8 already deletes that file in `157d7b0`; left it to that branch to avoid a modify/delete conflict. Merge both for a clean docs scan.

## Risk and checks

Omarchy, tmux 3.8. Used unique `tmux -L trim7-… -f <worktree>/config/tmux/tmux.conf` servers with scratch HOME, XDG config and TPM path. No default server touched. Scratch servers stopped and fixtures removed. No desktop windows opened.

- Started and reloaded without plugins and with TPM plus both plugins. No config diagnostics. `default-shell /usr/bin/zsh`, `status-interval 15`, `@local loaded`, `mouse on`, `history-limit 100000`.
- PTY input and tmux state checks: `both prefixes passed through`, `v s cwd h l j k ; OK`, HJKL swapped pane IDs, Ctrl-h/l changed width 59→69→59, Ctrl-j/k height 18→8→18, `z = R b c Tab w OK`, `r reload OK`. Tested vi entry, selection, rectangle, quit, `test ] OK`, `V Enter OK`. With no Wayland: `copy-command ''`, `test buffer fallback OK`.
- Before removal, confirmed Yank's prefix y binding loaded. With Yank, without plugins, and with the final pair: `send-keys` in vi mode plus SGR mouse drag/release through a PTY gave `y alpha True`, `Enter betaa True`, `drag gamma True` against both tmux and `wl-paste -n`. The copy tests restored saved clipboard text byte-for-byte. A separate Extrakto Enter test overwrote the clipboard with `unique737`; restored the most recent non-test PNG from Omarchy history and verified its bytes. The clipboard changed during testing, so I cannot confirm the final selection equals the initial one.
- `task tmux:sync` inside the scratch environment used local Git mirrors of the installed plugins via URL rewrites (not a network test). TPM and both plugins reported `download success` and `update success`; after clean: `['tpm', 'tmux-ff', 'extrakto']`. Actual popup selections: `P OK`, `M-P OK`, `F insert OK` (verified inserted input bytes). Upstream FF calls `gwc`, absent here, but both selections succeeded.
- `zsh -ic 'echo ok'` → `ok` (live shell smoke check); Git email resolves. macOS shell and pbcopy, private overrides, real desktop mouse and editor wheel routing unverified. Existing tmux servers may retain removed bindings on reload; test with a fresh socket. No ticket closure or merge.

`task ci:run` exit 0, tail:

```text
Ran 10 tests in 3.748s

OK
...........
----------------------------------------------------------------------
Ran 23 tests in 7.014s

OK
✅ All CI checks passed
```

## Try it

From the checkout with the new config linked and plugins installed, start `tmux -L fallback-check new -s try`. Use Ctrl-Z as prefix: `v`, `s`, `h`, `l` should land at top right. `c` then `Tab` returns. `P` picks windows, Alt+Shift+P picks panes, `F` then Tab inserts selected output. Drag a word and paste in another app; repeat using prefix `[`, `v`, motion and `y` or Enter. Check the status line shows session, windows and clock. From outside that test session, `tmux -L fallback-check kill-server` removes only that test server.
