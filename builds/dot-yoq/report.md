# dot-yoq — ready for publication

Commit `324def74424e03081994050ebdf1cae2a1d0f701` restores house Starship selection on every platform. Only `zshrc` changed (+3/−10). `git diff --exit-code 4872002^ HEAD -- zshrc` returned 0. Neither README.md nor docs/post_install.md says Omarchy uses the stock prompt, so neither needed editing.

## Evidence

Scratch HOME linked the worktree's zshenv, zshrc and config/starship; copied Zinit, empty additional zsh config, no inherited environment except explicit HOME, TERM and PATH. Same worktree and `starship prompt --terminal-width 100` both times. Output below omits ANSI and zsh escape wrappers.

Before (house-path assertion exited 1):

```text
/usr/share/omarchy/config/starship.toml
dotfiles-houseprompt fix/dot-yoq-restore-house-prompt ? ❯
```

After (assertion exited 0, before commit):

```text
/tmp/tmp.apPdrKKGjD/.config/starship/starship.toml
 󰣇  …/dotfiles-houseprompt   fix/dot-yoq-restore-house-prompt !1 ?1   +3 -10·······  21:26:34
❯
```

## Review against d848e8f1ead3ee5a7fe592b2d04bb32c95e51901

- Standards: no findings. Exact prior block, no formatting churn or machine-specific values.
- Spec: no findings. House segments restored, no Omarchy selection or unset. Ghostty, Delta and bat untouched.
- Risk: no findings. Probed inherited packaged config: readable house file wins by design; temporarily removing the scratch link preserved the inherited value. No macOS runtime test; same code as before the regression.

## Final gate

`zsh -ic 'echo $STARSHIP_CONFIG'` printed only `/tmp/tmp.apPdrKKGjD/.config/starship/starship.toml`; `zsh -ic 'echo ok'` printed only `ok`. Git email resolved. `docket check`: valid, no errors, five unrelated stale go warnings; worktree hook also warned about three unrelated claims. Final `task ci:run` exited 0 (nine suites OK): `✅ All CI checks passed`.

## Try it

From the build worktree, run:

```sh
env -i HOME=/tmp/tmp.apPdrKKGjD PATH=/usr/bin:/bin TERM=xterm-256color zsh -i
```

Expect OS, directory, branch and clock on the first line and ❯ below. Type `exit`. No browser, preview unit, database or recording applies.

Remaining: coordinator publication, live-shell check and ticket closure. No push or live config changes. No test terminals started. Pre-existing untracked `.pi/` left alone.
