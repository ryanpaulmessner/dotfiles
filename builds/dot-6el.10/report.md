# dot-6el.10 — desktop font, prompt and palettes

Branch `refactor/dot-6el.10-follow-desktop`, actual base `7fa905d1d7ea3aa2ff307075f6bbdf17e237d0ac` (the later base in the brief). No push or live changes. **Owner check:** the existing live bat cache reports an incompatible version. See Try it.

- `cbcca25` committed both supplied tickets first, unchanged.
- `29fddec` removed Ghostty’s fixed FiraCode/JetBrains list and 11-point size. The stock include itself pins JetBrains; the picker edits only the entry file, not includes. `house.conf` clears that list and selects the `monospace` alias updated by `omarchy-font-set:88–107`. Stock size here is 9. Same include order, local override, split/tab bindings and window zoom policy.
- `4872002` kept Zsh and `starship init zsh`. Omarchy’s `default/bash/init:137–164` uses Starship with an override or `~/.config/starship.toml`, which compared identical here to `/usr/share/omarchy/config/starship.toml`. Zsh drops an inherited nested house path, keeps other overrides, and falls back to the package if the home preset is absent. macOS keeps the segmented prompt: the TOML is portable but the installed preset/path is not; no vendored fork. Replaced obsolete Powerlevel10k instructions in `docs/post_install.md`, displayed by `taskfiles/dotfiles.yml:140`.
- `5132aa5` replaced Delta’s Tokyo Night/Monokai feature, fixed backgrounds and line colors with ANSI syntax, red/green changes and reverse bold emphasis. Preserved effective side-by-side layout, labels, links, navigation and numbers. bat selects `ansi` as in Omarchy’s Bash envs. Left the optional theme asset and existing cache task available, not selected. No changes to the separate lazygit config skipped on Omarchy.

## Checks and text renders

Scratch HOME inside worktree, copied installed Zinit, worktree startup files and config, no relinking the owner’s home. `HOME=$h ZDOTDIR=$h zsh -ic 'echo ok'` → `ok`, no diagnostics. Inherited old preset → default; removed scratch home preset → `/usr/share/omarchy/config/starship.toml`; separate explicit override survived. `git config --get user.email` resolved (value withheld). `ghostty +validate-config` exit 0; `+show-config` → `font-family = monospace`, `font-size = 9`, `ctrl+space>h=goto_split:left`. Two isolated fontconfig mappings gave `ghostty +show-face --cp=65` → `JetBrainsMono NF`, then `FiraCode Nerd Font`. No desktop switch or windows.

Text captures from `config/` with base vs changed `.zshrc`, `.gitconfig` and `BAT_CONFIG_PATH`. Ran `starship prompt --terminal-width 100`, `delta --paging=never --width=52` on a Python patch, and `bat -l py -pp --color=always` with a scratch cache. OSC links, ANSI and repeated headers stripped below. Counts include scratch fixtures. Same glyphs in both palettes; color annotations below resolve actual output via Omarchy’s `default/themed/ghostty.conf.tpl` and each theme’s `colors.toml`, not screenshots. An assertion rejected extended/indexed RGB escapes in all three after samples.

```text
Before
 󰣇  …/dotfiles-follow/config   refactor/dot-6el.10-follow-deskt… !4 +1 ?33   +27 -53·  20:40:12
❯
│  1 │def f():            │  1 │def f():
│  2 │    return 1        │  2 │    return 2
    return 2

After
dotfiles-follow/config refactor/dot-6el.10-follow-desktop  ? ❯
│  1 │def f():            │  1 │def f():
│  2 │    return 1        │  2 │    return 2
    return 2
```

| Palette / stage | Prompt directory and branch | Delta `return 1` / `return 2` | bat `return` / `2` |
|---|---|---|---|
| Tokyo Night #1a1b26 before | backgrounds #449dab / #ad8ee6 | backgrounds #3a273a / #273849 | #bb9af7 / #ff9e64 |
| Tokyo Night after | text #449dab / #449dab | text #f7768e / #9ece6a | #ad8ee6 / #e0af68 |
| Catppuccin Latte #eff1f5 before | backgrounds #179299 / #ea76cb | backgrounds #3a273a / #273849 | #bb9af7 / #ff9e64 |
| Catppuccin Latte after | text #179299 / #179299 | text #d20f39 / #40a02b | #ea76cb / #df8e1d |

Delta’s changed digits previously had #6b2e43 / #305f6f backgrounds; now bold reverse video. `delta --show-config` confirmed ANSI syntax and named colors including blank-line markers. Delta needed scratch `~/.gitconfig`; `GIT_CONFIG_GLOBAL` alone did not select it.

`git diff --check 7fa905d...HEAD` clean. `docket check` valid, zero errors, five pre-existing stale go warnings. First Ghostty commit attempt failed dprint on the temporary stock TOML. Removed scratch fixtures; formatting, all normal hooks and standalone CI passed. Only pre-existing untracked `.pi/` remains.

`task ci:run` tail (exit 0):

```text
Ran 10 tests in 3.385s

OK
...........
----------------------------------------------------------------------
Ran 23 tests in 7.123s

OK
✅ All CI checks passed
```

## Review against 7fa905d

### Standards
No findings. Reviewed the seven files against AGENTS.md and the review baseline. No new machine identity, link operations, or formatting churn.

### Spec
No missing ticket items found. Installer copy, clean Zsh startup and paired palette text renders above. No Mac available; did not verify macOS Ghostty’s generic-family fallback, size, or prompt. No live theme or font change, GUI reload or interactive pager test.

### Risk
The critical assumption that Ghostty actually resolves `monospace` rather than retaining the included family held in the installed binary with two mappings. The old segmented prompt can time out probing Node at repo root; stock no longer asks for that module. Separate pre-existing machine issue: `bat --list-themes` reported incompatible user caches with bat 0.27.0. I did not rebuild or remove live caches. This can block bat regardless of the preset. No identified branch regression; owner should verify the cache before relying on live output.

## Try it

After integration, open a **new** Ghostty and Zsh in a Git checkout. Compare `omarchy font current` with `ghostty +show-face --cp=65` (face names can abbreviate). Expect the compact directory/branch/status prompt, and the same Ctrl+Space split and tab chords. Run `git show --color=always HEAD | delta` and `bat -l sh -pp --color=always <<< 'echo "hello"'`. If bat reports the incompatible cache, run `bat cache --build` yourself and retry. When you next change desktop themes, repeat: red/green diff text and syntax should use the new palette without changing config.
