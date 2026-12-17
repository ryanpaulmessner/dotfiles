# dot-6el.10 integration round

- `b0c06a1` merged `origin/master` (`653b7f8`). **No conflicts.** Ghostty auto-merged master’s WezTerm cleanup with the monospace change. `cmp` confirmed `tickets/dot-6el.md` already matches the main checkout byte for byte.
- `110cf0d` matched `docs/post_install.md` exactly to queued dot-6el.13 (`60ae441`), so there is no extra prompt edit against that version. No added apt:sync, Ubuntu, WSL or WezTerm references.
- Scratch HOME: `zsh -ic 'echo ok'` → `ok`; stock, packaged fallback and explicit override checked. Ghostty validation passed; size 9, Ctrl+Space h intact, `+show-face` followed JetBrainsMono NF → FiraCode Nerd Font. Repeated before/after prompt, Delta and bat renders against merged master; ANSI assertions passed, same Tokyo Night and Catppuccin Latte colors as round one. Git email resolved. No live changes; macOS untested, live bat cache caveat unchanged.
- `git diff --check` clean, `docket check` valid (five existing warnings), both commits passed hooks. Standalone `task ci:run`: `Ran 23 tests in 9.641s` / `OK` / `✅ All CI checks passed`. Only pre-existing untracked `.pi/` remains. No push.
