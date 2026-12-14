# dot-6el.13 integration — bb744d3

Merged origin/master `653b7f8` into `60ae441`. No push. Four conflicts:

- `docs/NEXT-STEPS.md`: kept master’s deletion; our only edits repaired historical paths.
- `docs/wsl2-performance-roadmap.md`: same resolution.
- `docs/README.md`: kept the compact history index and archive link instead of restoring the obsolete session list.
- `installer/README.md`: kept master’s two platforms and pacman prerequisite, plus our macOS Git/SSH prerequisites, Homebrew Ghostty, asdf and Mac verification caveat.

`README.md` auto-merged. Removed `apt:sync` and checked the two remaining package tasks and Ghostty cask. No retired platform references in active setup guides. `cmp` verified `tickets/dot-6el.md` already matches the main checkout. The only added Docket allowance remains `docs/sessions/archive/*.md`.

Checks: hooks and `git diff --check origin/master...HEAD` passed; `docket check` valid with five existing stale go warnings. JSON parsed (`hooks: {}`). 31 archive files. Rendered link check: 44 files, 32 relative links, 0 broken (extended the first report’s checker to validate the new KEYBINDINGS heading fragment). `task dot:leaks`: 2273 commits, no leaks. `task ci:run`: `✅ All CI checks passed`. No macOS runtime verification. No tracked changes left.