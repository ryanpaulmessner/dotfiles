---
id: dot-6el.15
title: "Neovim: remove and swap the plugins the owner picked"
type: task
status: closed
priority: 2
parent: dot-6el
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-13
closed: 2026-12-13
close_reason: "Merged in pull request 57 (owner approved, dot-q-0b03d373a42f0c52). Owner to run task nvim:restore; local lock drift discarded with his accept (dot-q-d8dbddb2bb3ea9ca)."
---

Research: builds/dot-6el.3/report.md in the main checkout (paths relative to config/nvim). Owner pick dot-q-80f34ce20e9ae231 (2026-12-13). Picks 1, 3, 4, 5, 6 and 7.

## Change
1. Safe cleanup: the two key mappings for the missing Claude history command, the duplicate plugin spec, the extra Marksman source checkout (the Markdown extra already provides the server).
3. Snacks owns prompts and search: remove Dressing (its own spec and the Avante dependency entry together); replace the word-search mappings with the Snacks picker in normal and visual mode.
4. Remove the separate Copilot Lua plugin. Native Copilot through LazyVim, the Claude bridge and Avante with Ollama stay.
5. Remove the Vim drills game and Hardtime.
6. Remove Twilight and breadcrumbs, including the Navic status line component. Tabs and sticky context stay.
7. Swap the colour swatch plugin for its community fork with the same settings (all filetypes, Lazy excluded); use one icon provider (mini.icons with its devicons shim) after checking Oil, Trouble, the status line, Avante and the Markdown renderer.

## Rules
- Do not upgrade anything else: pins of untouched plugins stay byte-identical in lazy-lock.json (the upgrade pass is its own ticket and follows this one).
- Test with scratch XDG config, data, state and cache folders pointing at a copy of the worktree's config: restore, load every plugin headless, checkhealth, exercise each changed mapping with a scripted run. Never write to the live nvim data folder.
- Plenary stays (three kept plugins need it).

## Acceptance
- [ ] Headless start with zero errors; each removed plugin absent from the lock; each kept mapping resolves.
- [ ] KEYBINDINGS.md matches. task ci:run passes.
