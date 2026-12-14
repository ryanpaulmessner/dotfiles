## Summary

On Omarchy the terminal font, the prompt and the diff and pager colours now come from the desktop instead of from fixed values in dotfiles.

```diff
 config/ghostty/house.conf
-  font-family = FiraCode Nerd Font, JetBrainsMono Nerd Font;  font-size = 11
+  font-family = monospace        # the alias Omarchy's font picker updates; size falls back to stock (9 here)
 zshrc
+  on Omarchy: Starship uses Omarchy's own preset (~/.config/starship.toml, else the packaged one)
   elsewhere: the house segmented prompt as before
 gitconfig [delta]
-  Tokyo Night feature, Monokai syntax theme, fixed hex backgrounds
+  syntax-theme = ansi; red/green text; bold reverse for the changed words
 config/bat/config
-  --theme="tokyonight_storm"
+  --theme=ansi
 docs/post_install.md             # same text as pull request 55
```

Side-by-side diffs, line numbers, labels, hyperlinks, Ghostty splits and tabs are unchanged.

## Try it

`zshrc`, `gitconfig` and the Ghostty and bat configs are linked, so this is live on merge. Open a new Ghostty window in a Git checkout:

```sh
ghostty +show-face --cp=65          # should name the font shown by: omarchy font current
git show --color=always HEAD | delta
bat -l sh -pp --color=always <<< 'echo "hello"'
```

Expect a compact prompt (directory, branch, status), smaller text than before (9 pt instead of 11), and diff colours that change with the next theme switch. If `bat` complains about an incompatible cache, run `bat cache --build` (a machine issue that predates this change).

## Evidence

- **Before / after**, text renders under a scratch HOME (colours resolved from Omarchy's theme files, not screenshots):

| Palette | Prompt directory / branch | Delta removed / added | bat keyword / number |
|---|---|---|---|
| Tokyo Night before | backgrounds #449dab / #ad8ee6 | backgrounds #3a273a / #273849 | #bb9af7 / #ff9e64 |
| Tokyo Night after | text #449dab / #449dab | text #f7768e / #9ece6a | #ad8ee6 / #e0af68 |
| Catppuccin Latte before | backgrounds #179299 / #ea76cb | backgrounds #3a273a / #273849 (dark, wrong on a light theme) | #bb9af7 / #ff9e64 |
| Catppuccin Latte after | text #179299 / #179299 | text #d20f39 / #40a02b | #ea76cb / #df8e1d |

- `ghostty +validate-config` exits 0; with two fontconfig mappings `+show-face` followed JetBrainsMono, then FiraCode. `zsh -ic 'echo ok'` prints `ok` with no diagnostics; an explicit `STARSHIP_CONFIG` override survives.
- `task ci:run`: `✅ All CI checks passed` on the branch with master merged in. The coordinator read the full diff.
- **Not verified:** no screenshots (taking them means changing the owner's live font and theme while he works); a live theme or font switch; macOS, where Ghostty resolving `monospace` is untested.

## Merge Danger

**Door:** two-way

**Blast Radius:** terminal

Every new shell and Ghostty window on this machine looks different after merge: stock prompt, smaller font, plain red and green diffs.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
