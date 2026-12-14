# dot-6el.19 — ready for integration

Branch `refactor/dot-6el.19-retire-tool-configs`, base `7fa905d1d7ea3aa2ff307075f6bbdf17e237d0ac`.

- `a2f55ae` copied the ticket and its parent from main. The first commit attempt failed `missing parent: dot-6el`; t16s approved including the parent. Hooks passed on retry.
- `7745407` removed the XDG Cargo config, Go shell helper, misplaced pip config and Zinit GitHub helper. Skip `go` everywhere: main still has `config/go/telemetry/`, so deleting the tracked file alone leaves a link candidate. Kept its ignore rule because Go can write telemetry through legacy links. No package changes.
- `0b4cd29` skips Carapace and pg_format only on Omarchy and updates AGENTS.md. Both configs remain intact.

## Owner migration — Omarchy only

Based on the dot-6el.4 link inventory and main checkout directory contents, `cargo`, `python` and `zinit` will dangle after merge. `go` won't while telemetry remains; `carapace` and `pg_format` still have tracked targets. Skipping does not remove old links. I did not inspect or change live `~/.config`.

After merge, run these in your shell. Each command removes only a symlink pointing at the expected main checkout target, never the target or a real directory. If a guard fails, inspect that link before proceeding.

```sh
retire_link() {
  local link="$HOME/.config/$1"
  [ -L "$link" ] && [ "$(readlink "$link")" = "$HOME/dev/dotfiles/config/$1" ] && unlink "$link"
}
retire_link cargo
retire_link python
retire_link zinit
retire_link go
retire_link carapace
retire_link pg_format
```

Go telemetry stays in the checkout, ignored. Future links skip Go on all platforms. Keep Carapace and pg_format links on macOS.

## Standards

Ready. No open findings. Reviewed the three-dot diff; changes use the existing skip list, no replacement or backup changes. `git diff --check` clean. No new local paths or credentials. Pre-existing untracked `.pi/` left alone.

## Spec

Ready. No open findings. `git grep -inE 'config/(cargo|python|zinit)(/|\b)|go/env\.zsh|github\.zsh|pip\.conf' -- ':!tickets' ':!docs/sessions' ':!CHANGELOG.md'` → no matches (1). `git diff --exit-code 7fa905d...HEAD -- taskfiles/rust.yml zinitrc config/carapace config/pg_format .gitignore` → empty (0).

## Risk

Fixed: ignored Go state could reintroduce the folder link. `git check-ignore config/go/telemetry/local/example` → `config/go/telemetry/local/example`. Exercised the actual YAML folder shell block in a scratch tree with all config names plus `go/telemetry`, scratch HOME/XDG, platform predicate forced true/false, ln a no-op and mv/rsync fatal. Both exact-set assertions passed. Planned links:

```text
Omarchy: bat devserve gh-dash ghostty herdr herdr-app herdr-core nvim ripgrep starship tmux yamllint zsh
macOS: bat btop carapace devserve gh-dash ghostty hammerspoon herdr herdr-app herdr-core lazygit nvim pg_format ripgrep starship tmux wezterm yamllint zsh
```

No open code findings. Not assessed: native macOS runtime or personal overrides. Integration: preserve the all-platform Go exclusion and both new Omarchy exclusions when combining dot-6el.8/.9; recheck their plan. Owner migration above remains manual.

## Final gates

- `task doctor` (scratch HOME/XDG, core and ghostty/nvim/tmux fixture links only, offline mise with installed tools): `✅ All critical checks passed!` Expected no SSH key warning in scratch.
- `task ci:run`: suites 2, 7, 7, 8, 16, 10, 23 tests all OK; `✅ All CI checks passed` (0).
- Main `docket check`: `valid: true, errors: []`, existing stale go marks dot-oqs, dot-oj7, dot-s3c, dot-v8o, dot-w6t. Ticket in progress for coordinator close-out.
- No test terminals, preview, deployment, push or PR.
