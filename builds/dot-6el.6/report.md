Installation still prints a Powerlevel10k guide for a Starship shell (taskfiles/dotfiles.yml:138–142; zshrc:108–114).  
The README says sync skips packages; sync calls all three package tasks and relinks configs (README.md:222; taskfiles/dotfiles.yml:153–161).  
Codex still requests Beads on four events despite the docket rule (.codex/hooks.json:7,19,31,43; AGENTS.md:101,112).  
Keep macOS asdf instructions until bootstrap changes. Put Herdr and Ghostty ahead of optional tmux on Omarchy (installer/lib/shared.sh:20–22,36–57; AGENTS.md:29,43; installer/platforms/omarchy.sh:37).  
Treat the 34 sessions as history. Two have direct references worth preserving (.gitleaksignore:2; installer/README.md:171).

| Item | What it is | Evidence | Recommendation | Risk if removed |
|---|---|---|---|---|
| README.md:30–59,234–238 | Platform, tools and startup | WSL screenshot still tracked; target changed per brief. WezTerm and tmux remain in Brewfile:7,130. Omarchy skips WezTerm (taskfiles/dotfiles.yml:244). `mux` exists but airmux is in rust:tools:install, not the install sequence (aliases:231–251; taskfiles/rust.yml:12,33; taskfiles/dotfiles.yml:112–135). | Trim: rewrite as two platform profiles, add `coord` prerequisite and optional `mux`; retire WSL screenshot section with its asset if unused. | Lose onboarding and Mac context. |
| README.md:41–51,162–171 | Editor and release claims | .tool-versions:1 pins nightly. config/nvim/lazy-lock.json:9,12 pins Claude Code and copilot.lua, not copilot.vim; no CodeCompanion lock entry. config/nvim/lua/plugins/omarchy-theme.lua:3 makes TokyoNight a fallback. `git ls-files .github/workflows` returns only ci.yml; no release-please step there. | Trim: document installed plugins, qualify automatic releases pending external evidence. | Lose pointers to real pins and release history. |
| README.md:65–86,90–156,181–230 | Keys, bootstrap and maintenance | Duplicates KEYBINDINGS.md:7–24. Clone destination differs from installer/README.md:99–100 and .airmux.yml:5. Sync also installs hooks and restores pins (taskfiles/dotfiles.yml:153–173). `nvim:commit` commits, not syncs; `shell:lint` is `ci:shell:lint` (taskfiles/nvim.yml:27–43; taskfiles/ci.yml:16; taskfiles/shell.yml:5,23). | Trim: link one key chart, reconcile checkout location, correct comparison and commands. Add first-link close/backup and doctor steps (taskfiles/dotfiles.yml:243–286; Taskfile.dist.yml:156). | Lose entry point. |
| AGENTS.md:3–56,99–115 | Live repo rules, checks, tracker | WSL header conflicts with new scope. FILES omits the separate shared-guide and hook links (taskfiles/dotfiles.yml:190–231). Core config/templates are allowed, not shipped: `git ls-files config/herdr-core` returns only .gitignore:1–6. CI also runs backup and hook tests (taskfiles/ci.yml:51–69). | Keep: update header, link effects, tests and tracking vs presence. Preserve approval rules :60–97 and local overrides (zshrc:69; zshenv:48; aliases:304; gitconfig:136; config/tmux/tmux.conf:278). | CLAUDE.md is a symlink (git mode 120000); deleting breaks both guides. |
| agents/dev-root/AGENTS.md:25,33,44–59 | Shared policy and machine assumptions | Linked conditionally by taskfiles/dotfiles.yml:225–227. WSL environment, clipboard and game location no longer match brief. Foreman references explicitly concern other repos. Local policy :49–53 should not imply all tracked code complies (zshrc:39,49). | Trim: replace platform assumptions with per-platform discovery; keep shared safety and cross-repo exceptions pending confirmation. | Changes guidance across projects. |
| installer/README.md:9–84,86–165 | Two-stage install | setup.sh:5–36 exports PLATFORM and handles unsupported; installer/lib/detect-os.sh:20–23,38–49 requires Ubuntu ID, not Debian alone. shared.sh:13–22 checks Git even on Omarchy; :36–57 checks SSH and clones asdf 0.14.1 when absent elsewhere. Task comes from installer/platforms/darwin.sh:44–54 or omarchy.sh:16–31. | Keep: rewrite prerequisites, remove Debian and version guarantees, separate implemented Ubuntu route from supported targets. Add mise/uv, docket checkout and manual role notes (taskfiles/mise.yml:11–20; Taskfile.dist.yml:116–137). | Lose bootstrap troubleshooting and Mac side effects (darwin.sh:14–18,59–83). |
| .agents/skills/beads/SKILL.md:3–26 | Directs agents to run bd | Conflicts with AGENTS.md:101,112 and lefthook.yml:15–16. | Remove with its metadata. | Lose old tracker instructions only. |
| .agents/skills/beads/agents/openai.yaml:1–4 | Beads selector and prompt | Explicitly routes durable work to Beads, unlike agents/dev-root/AGENTS.md:33. | Remove with skill. | Orphan selector if left alone. |
| .codex/hooks.json:3–49 | Four bd calls, including prompt submission | Commands :7,19,31,43; not the Git runner (lefthook.yml:3–5). | Remove after checking Codex usage. Do not convert events blindly. | Lose automatic context refresh if used elsewhere. |
| .codex/config.toml:1–2 | Enables hooks | Only tracked sibling is hooks.json (`git ls-files .codex`). | Ask: remove if no other hooks depend on it. | Could affect non-repo hooks. |
| Legacy safeguards | Exclusions, not activation | .gitignore:35–36; dprint.json:52–53; taskfiles/dotfiles.yml:308–311. | Keep protective ignores and hooksPath warning; trim dead format exclusions after removal. | Local state could become stageable. |
| asdf and mise | Both are wired | taskfiles/asdf.yml:5–27,44–51 guards main paths, not all subtasks. config/zsh/asdf.zsh:5–14; config/zsh/mise.zsh:4–7 gives asdf precedence. taskfiles/zig.yml:8–10 and rust.yml:10 use `set -u`; session 2026-06-11:16–33 describes the old syntax split. renovate.json:6 names the manager. | Keep: label by platform. Check old bootstrap vs newer CLI on clean Mac before deprecating either. | Break language tasks or updates. |
| docs/post_install.md:7–13,25–29 | End-of-install wizard | Printed by taskfiles/dotfiles.yml:138–142; zshrc:108–114 initializes Starship. | Keep path, rewrite to Starship, doctor and platform follow-up. | Missing file in three output branches. |
| docs/README.md:21–89 | Session index with upkeep rule | Nine session links for 34 tracked notes; omits specs and current vs historical status. | Trim: replace manual list with live guides, specs and one archive link. | Lose navigation. |
| docs/ROADMAP.md:107,927–992,1100–1123 | Old priority list and inventory | Dadbod listed unconfigured despite config/nvim/lua/plugins/dadbod.lua:5–13. vim-test gap still visible in keymap table without plugin. | Ask: extract still-wanted ideas to docket, then archive. | Unfiled ideas, especially snippets and automation (:107,499). |
| docs/NEXT-STEPS.md:17–53,89–151 | WSL baseline handoff | Sends future sessions into the retired platform and clipboard guide; contrast AGENTS.md:22–46. | Remove from active docs; archive with WSL plan. | Lose old experiment sequence. |
| docs/wsl2-performance-roadmap.md:32–78,419–468,580 | Baseline, targets and templates | Baseline explicitly pending, not measurements. No surviving target in brief. | Remove from active docs; archive. | Lose benchmark design. |
| docs/clipboard-integration-test.md:12–19,53–55,92 | WSL copy checklist | Mouse auto-copy contradicts unbinds in config/tmux/tmux.conf:302–303. Mac and Wayland overrides :304–310 absent. | Trim: merge only keyboard test into optional tmux section; archive original. | Lose reproducible copy checks. |
| docs/ghostty-integration-plan.md:1,32–59,66–68 | Parked proposal | Includes and native bindings shipped (config/ghostty/config:9–15; house.conf:6–42); Brewfile:7 still selects WezTerm. | Trim: merge shipped keys, retain Mac question, archive Windows exploration. | Lose rationale for native splits. |
| docs/briefs/dotfiles-retro.md:5–20 | Past execution instructions | Would reintroduce Beads and pre-push CI. lefthook.yml:6–23 uses docket and commit-msg. | Remove from active guidance; archive separately from report. | Lose original constraints. |
| docs/specs/herdr-workspace.md:24–27,76,97–105 | Workspace decisions | Tracker transition is historical; new `coord` delegates to coordinator-start (aliases:233–251). tickets/dot-7zo.11.md:20 and dot-7zo.13.md:21 cite decisions. | Keep as dated record, link current rules AGENTS.md:41–49,60–75. | Break decision references. |
| docs/specs/herdr-workspace.design.md:15–37,84–103 | Old polling vs proposed message flow | :96 shows builder template; companion spec :103–105 says no core template. Only .gitignore tracked in config/herdr-core. | Keep diagrams with historical label and correction pointer. | Lose state transitions and failure modes. |
| KEYBINDINGS.md:3–24,64–120,363–382 | Shared leaders | Herdr Ctrl-S and native splits absent (config/herdr-app/keys.json:54–62); Ghostty Ctrl-Space absent (config/ghostty/house.conf:23–42). tmux prefixes correct, but :111 clear is rebound to resize (config/tmux/tmux.conf:56,62–65,135). WezTerm uppercase directions all open a picker (config/wezterm/wezterm.lua:304–323). | Keep: split by host, distinguish nested prefix conflict, move tmux off main path. | Lose optional tmux and Mac keys. |
| KEYBINDINGS.md:28–60,178–361 | Shell and editor | zinitrc:24–30; config/zsh/keybindings.zsh:15–59 makes FZF conditional. config/nvim/lua/config/keymaps.lua:131–164,175–186,269–284 backs resize, clipboard, Claude. :229–233 only defines vim_test_mappings; `git grep vim_test_mappings config/nvim` finds no consumer; no vim-test in lock. | Trim: qualify widget availability and hide testing :288–296 pending verification. | Lose useful editor reference. |
| docs/sessions/2025-01-19-claude-history-tracker.md:1 | History tracker | No tracked config/nvim/lua/claude-history module; config/nvim/lua/plugins/claude-code.lua:18–24 comments out local dependency. | Remove: archive | Tracker design |
| docs/sessions/2025-01-19-ruby-upgrade-and-cleanup.md:20 | Ruby pin and asdf-only correction | .tool-versions:2 now 3.4.4; taskfiles/mise.yml:11–20 adds second path. | Remove: archive | Rails rationale |
| docs/sessions/2025-11-19-claude-history-multi-pane-ui.md:4,123 | Three-pane picker | Picker file absent; config/nvim/lua/config/keymaps.lua:289,296 still requires it. | Ask: archive after deciding on picker | UI design |
| docs/sessions/2025-11-19-claude-history-viewer.md:1 | History viewer | Superseded by multi-pane note :4–8; same missing module as tracker. | Remove: archive | Original interaction |
| docs/sessions/2025-11-19-elixir-phoenix-setup.md:34–67 | Elixir/Phoenix provisioning | No Erlang/Elixir in .tool-versions:1–10 or Taskfile.dist.yml:21–97 includes; config/nvim/lua/plugins/lspconfig.lua:82–85 still uses ElixirLS. | Trim: save project prerequisites | Mac setup clues |
| docs/sessions/2025-11-20-wsl2-ubuntu-installation.md:1 | Ubuntu installation | installer/platforms/ubuntu.sh:18–50 still exists; outside new target. | Remove: archive | Legacy recovery |
| docs/sessions/2025-11-21-airmux-installation-setup.md:134–137 | Airmux tasks | No airmux tasks in taskfiles/tmux.yml:9–60; taskfiles/rust.yml:33 installs it. | Trim: merge optional command | Session setup |
| docs/sessions/2025-11-21-erlang-lsp-neovim-architecture-fix.md:25–53 | Erlang and rebar architecture | Root pins no longer supply them (.tool-versions:1–10). No new Mac verification. | Trim: save architecture check | LSP diagnosis |
| docs/sessions/2025-11-21-installer-refactoring.md:1 | Bootstrap refactor | setup.sh:5–36 now also dispatches Omarchy; installer/README.md:171 cites this. | Keep as history | Inbound reference |
| docs/sessions/2025-11-21-readme-audit.md:16–19 | Wrong clone URL | README.md:149 already changed. Different destination remains at installer/README.md:99. | Remove: archive | Old audit trail |
| docs/sessions/2025-11-21-tmux-escape-sequences-ssh-context.md:5,20–23 | SSH prompt escape diagnosis | Powerlevel10k premise superseded by zshrc:108–114. | Remove: archive | Old prompt workaround |
| docs/sessions/2025-11-21-wezterm-consolidation-neovim-nightly-fixes.md:8–16 | WezTerm-only target | installer/platforms/omarchy.sh:37 sets Ghostty; .tool-versions:1 still nightly. | Remove: archive | Nightly compatibility history |
| docs/sessions/2025-11-21-wezterm-wsl-cross-platform-fixes.md:55–66 | Windows config copy | taskfiles/dotfiles.yml:155 still calls wezterm:sync; Omarchy skips link :244. | Remove: archive | WSL setup |
| docs/sessions/2025-11-22-build-tool-completions-fix.md:11,94 | Mix timing and generated completions | Task alias still real (Taskfile.dist.yml:36–38); current order zinitrc:46–62, config/zsh/completions.zsh:42–43,65–84. | Trim: keep ordering note | Completion regressions |
| docs/sessions/2025-11-22-dead-code-audit-cleanup.md:165,463–472 | Cleanup leftovers and language tasks | Ruby and Elixir files exist but neither exposed by Taskfile.dist.yml:21–97. | Remove: archive after checking leftovers | Deferred cleanup |
| docs/sessions/2025-11-22-fzf-tab-ssh-completion-wsl2-fix.md:1 | WSL SSH completion | Host parsing and CR stripping remain config/zsh/fzf-tab.zsh:27–43. Not Windows-only logic. | Trim: keep parser rationale | Cross-platform completion |
| docs/sessions/2025-11-22-macos-unified-keybind-fixes-and-rust-consolidation.md:215–242 | Mac keys and Rust migration | taskfiles/rust.yml:10,33 uses set -u and installs airmux; config/wezterm/wezterm.lua:304–323 is interactive. | Trim: merge still-current keys | Mac troubleshooting |
| docs/sessions/2025-11-22-tmux-leader-key-change.md:9 | Prefix migration | Ctrl-Z remains secondary, config/tmux/tmux.conf:62–65; Herdr also takes Ctrl-S (keys.json:62). | Trim: merge caveat | Nested keys |
| docs/sessions/2025-11-22-tmux-smart-pane-navigation-fix.md:1 | Smart pane helper | scripts/tmux-smart-select-pane.sh:2–4,50–55 exists; config/tmux/tmux.conf:49–52 assumes hidden checkout not README.md:149–152. | Trim: keep path caveat | Nonstandard navigation |
| docs/sessions/2025-11-22-tool-versions-cleanup-docs-reorganization.md:9 | Neovim-only pins and docs cleanup | .tool-versions:1–10 now ten entries; docs/README.md:25–73 incomplete. | Remove: archive | Earlier scope decision |
| docs/sessions/2025-11-22-version-13-release-and-cleanup.md:9–12 | v13 cleanup | Historical milestone, not current release wiring (.github/workflows/ci.yml:1–12). | Remove: archive | Release rationale |
| docs/sessions/2025-11-22-zsh-completion-fixes-and-wow-setup.md:5–11 | Completion and addon setup | Current preview config/zsh/fzf-tab.zsh:20–22; shared platform assumptions agents/dev-root/AGENTS.md:44–48 obsolete. | Trim: separate shell from game notes | Addon context |
| docs/sessions/2025-11-22-zsh-stty-ctrl-z-fixes.md:27–35 | TTY and suspension | Guard remains config/zsh/settings.zsh:2–4; prefix2 config/tmux/tmux.conf:63. | Trim: retain TTY reason | Noninteractive startup |
| docs/sessions/2025-11-23-clipboard-conflict-resolution.md:4–6 | OSC 52 conflicts | config/tmux/tmux.conf:293–310 scopes disable to WSL, not general advice. | Remove: archive | Conflict diagnosis |
| docs/sessions/2025-11-23-clipboard-plugin-load-order-fix.md:9–14 | Plugin load order | Post-plugin overrides still matter for both surviving systems (config/tmux/tmux.conf:289–310). | Trim: keep order note | Copy regression |
| docs/sessions/2025-11-23-wsl2-clipboard-integration.md:5–19 | Initial WSL copy | Mouse behavior superseded by config/tmux/tmux.conf:302–303. | Remove: archive | Legacy bridge |
| docs/sessions/2025-11-23-wsl2-clipboard-paste-fix.md:4–12 | Windows paste failure | WSL-specific clipboard off at config/tmux/tmux.conf:299; missing Wayland path :309–310. | Remove: archive | OSC workaround |
| docs/sessions/2025-11-24-keybindings-cheat-sheet.md:1 | Cheat sheet creation | KEYBINDINGS.md:3,365–370 lacks newer hosts; use live chart instead. | Remove: archive | Original scope |
| docs/sessions/2025-11-24-vim-usage-analysis.md:1–4 | Editor usage sample | Dated observation, not current demand. Compare actual mappings config/nvim/lua/config/keymaps.lua:175–186. | Ask: retire public sample, avoid copying data | Historical preferences |
| docs/sessions/2025-11-24-zsh-vi-mode-implementation.md:10,25 | Vi mode supersedes Alt navigation | Still loaded zinitrc:24–31; current widgets config/zsh/keybindings.zsh:15–59. | Trim: merge mode settings | Initialization order |
| docs/sessions/2025-11-24-zsh-vim-navigation-unification.md:4 | Partial Alt navigation | Explicitly replaced by vi-mode session :10,25. | Remove: archive | Rejected alternative |
| docs/sessions/2025-12-03-zig-support-and-completions-fix.md:30 | Zig and asdf global | Reversed by taskfiles/zig.yml:10,40 and June migration :33. | Remove: archive | Older CLI compatibility |
| docs/sessions/2026-06-11-asdf-set-tmux-clipboard-blink-prebuilt.md:16–33,39–41,74 | asdf set, Mac clipboard, blink binaries | Still reflected taskfiles/rust.yml:10, config/tmux/tmux.conf:304–310 and config/nvim/lua/plugins/blink-cmp.lua:7. Missing bootstrap mismatch and Wayland. | Keep: cross-link troubleshooting | Three regression explanations |
| docs/sessions/dotfiles-retro.md:27–45,115–147 | Retro and leak baseline | Beads obsolete (lefthook.yml:15–18); .gitleaksignore:2 cites rationale. | Keep as historical evidence | Break baseline explanation |

## Choices for the owner

1. Remove the Beads skill, metadata and Codex commands together? I recommend yes. Retire the feature switch only if no other hook needs it. Keep the prohibition and protective ignores.
2. Which Mac defaults should the guide promise? Document WezTerm and asdf as wired, not guaranteed. Keep Ghostty on Omarchy and defer a Mac switch until tested.
3. Keep `mux` as a supported fallback? I recommend one optional section, including the checkout assumption, not a startup requirement. Keep tmux itself.
4. Which history needs browsing outside Git? Keep the linked retro, installer history, Herdr decisions and June migration. Move the rest out of active navigation after saving selected troubleshooting notes. Removing a file does not remove earlier public copies.
5. Carry any roadmap items or the history picker forward? Preserve only explicitly wanted work as docket tickets; do not revive old commands. Confirm cross-repo tracker cutovers before changing shared foreman instructions.

## What I could not verify

`git rev-parse HEAD` returned 7fa905d1d7ea3aa2ff307075f6bbdf17e237d0ac on docs/dot-6el.6-prune-docs. `git diff --stat 9972ba0 HEAD` showed 12 changed files, including AGENTS.md and taskfiles/ci.yml. Citations use HEAD, not the brief’s older base. Both `docket show dot-6el` and `docket show dot-6el.6` returned “ticket not found” here. The brief supplies the platform decisions.

Static repo evidence only. No Mac, bootstrap, shell startup, interactive keys, plugin defaults, host settings, external skills, historical timings, external releases, service state or Codex invocation tested. No personal files or history consulted. A missing tracked module does not rule out a local install. The index below checks literal references, not every prose assertion or external command in historical transcripts. No outside product claims assumed.

## Evidence: command and path checks

Static comparison of 53 scoped files with `git ls-files`, Taskfile.dist.yml:21–99 (including namespace aliases) and included task definitions. Absent means no matching root route or exact tracked path today. Proposals, examples and negative mentions count. Dynamic names, nested includes, shell aliases, flags and external CLIs need separate validation.

| Task (qualified or recognized root verb) | Definition or status | References |
|---|---|---|
| `apt:sync` | taskfiles/apt.yml:15 | `README.md:105,121,225`; `docs/sessions/2025-11-22-version-13-release-and-cleanup.md:94,108,116,249` |
| `asdf:plugins:install` | taskfiles/asdf.yml:32 | `docs/sessions/dotfiles-retro.md:24` |
| `asdf:tools:install` | taskfiles/asdf.yml:44 | `docs/sessions/2025-11-22-dead-code-audit-cleanup.md:299,301,423,428`; `installer/README.md:60` |
| `brew:sync` | taskfiles/brew.yml:6 | `README.md:120,226`; `docs/sessions/2025-11-22-version-13-release-and-cleanup.md:65,95,115,249`; `installer/README.md:69` |
| `ci:fmt:check` | taskfiles/ci.yml:5 | `AGENTS.md:54` |
| `ci:run` | taskfiles/ci.yml:51 | `AGENTS.md:53,83`; `README.md:212`; `docs/briefs/dotfiles-retro.md:6,17`; `docs/sessions/dotfiles-retro.md:19,23,57,104,183`; `docs/specs/herdr-workspace.md:163` |
| `completions:generate` | taskfiles/completions.yml:6 | `docs/sessions/2025-11-22-build-tool-completions-fix.md:94,103,142–143,231,347` |
| `completions:sync` | taskfiles/completions.yml:66 | `docs/sessions/2025-11-22-build-tool-completions-fix.md:348` |
| `darwin:sync` | taskfiles/darwin.yml:41 | `docs/sessions/2025-11-22-version-13-release-and-cleanup.md:249` |
| `docket:install` | Taskfile.dist.yml:116 | `AGENTS.md:115` |
| `doctor` | Taskfile.dist.yml:156 | `AGENTS.md:37,58`; `docs/ROADMAP.md:916`; `docs/briefs/dotfiles-retro.md:17`; `docs/sessions/2025-11-21-installer-refactoring.md:19,202`; `docs/sessions/dotfiles-retro.md:63,98` |
| `dot:install` | taskfiles/dotfiles.yml:104 | `docs/briefs/dotfiles-retro.md:17`; `docs/sessions/2025-11-20-wsl2-ubuntu-installation.md:103,116,237` |
| `dot:leaks` | taskfiles/dotfiles.yml:295 | `AGENTS.md:57`; `docs/sessions/dotfiles-retro.md:200` |
| `dot:symlink` | taskfiles/dotfiles.yml:187 | `AGENTS.md:9`; `docs/specs/herdr-workspace.md:158` |
| `elixir:tools:install` | Absent | `docs/sessions/2025-11-22-dead-code-audit-cleanup.md:463,472` |
| `fmt` | Taskfile.dist.yml:149 | `AGENTS.md:54` |
| `install` | Taskfile.dist.yml:104 | `AGENTS.md:79`; `README.md:181,184,221,237`; `docs/ROADMAP.md:906,914,917`; `docs/sessions/2025-11-20-wsl2-ubuntu-installation.md:91`; `docs/sessions/2025-11-21-airmux-installation-setup.md:99,140`; `docs/sessions/2025-11-21-installer-refactoring.md:60,157,193,226`; `docs/sessions/2025-11-21-readme-audit.md:124`; `docs/sessions/2025-11-21-wezterm-wsl-cross-platform-fixes.md:68`; `docs/sessions/2025-11-22-dead-code-audit-cleanup.md:298–299`; `installer/README.md:49,121` |
| `install:postgres-role` | Taskfile.dist.yml:130 | `AGENTS.md:36` |
| `mac:sync` | Absent | `docs/sessions/2025-11-22-version-13-release-and-cleanup.md:64` |
| `mise:sync` | taskfiles/mise.yml:11 | `AGENTS.md:29`; `README.md:112,228`; `installer/README.md:61` |
| `nvim:commit` | taskfiles/nvim.yml:27 | `README.md:211` |
| `nvim:restore` | taskfiles/nvim.yml:5 | `AGENTS.md:38` |
| `pacman:sync` | taskfiles/pacman.yml:16 | `README.md:110,122,227`; `installer/README.md:83` |
| `ruby:install` | Absent | `docs/sessions/2025-11-22-dead-code-audit-cleanup.md:463,472` |
| `rust:install` | taskfiles/rust.yml:5 | `docs/sessions/2025-11-22-macos-unified-keybind-fixes-and-rust-consolidation.md:515`; `docs/sessions/2026-06-11-asdf-set-tmux-clipboard-blink-prebuilt.md:8,18,92` |
| `rust:tools:install` | taskfiles/rust.yml:12 | `docs/sessions/2025-11-22-macos-unified-keybind-fixes-and-rust-consolidation.md:174,515` |
| `shell:lint` | Absent | `README.md:213`; `docs/briefs/dotfiles-retro.md:10` |
| `sync` | Taskfile.dist.yml:110 | `AGENTS.md:79`; `README.md:192,195,199,222`; `docs/ROADMAP.md:914`; `docs/ghostty-integration-plan.md:67`; `docs/sessions/2025-11-21-airmux-installation-setup.md:100,141`; `docs/sessions/2025-11-21-erlang-lsp-neovim-architecture-fix.md:181,257`; `docs/sessions/2025-11-21-installer-refactoring.md:193,226`; `docs/sessions/2025-11-21-wezterm-wsl-cross-platform-fixes.md:68`; `docs/sessions/dotfiles-retro.md:220`; `installer/README.md:127` |
| `tmux:airmux:install` | Absent | `docs/sessions/2025-11-21-airmux-installation-setup.md:134` |
| `tmux:airmux:update` | Absent | `docs/sessions/2025-11-21-airmux-installation-setup.md:137` |
| `ubuntu:sync` | Absent | `docs/sessions/2025-11-22-version-13-release-and-cleanup.md:64` |
| `zig:install` | taskfiles/zig.yml:5 | `docs/sessions/2025-12-03-zig-support-and-completions-fix.md:79` |
| `zig:tools:install` | taskfiles/zig.yml:12 | `docs/sessions/2025-12-03-zig-support-and-completions-fix.md:82` |

| Repo-style file path (common extensions only) | Definition or status | References |
|---|---|---|
| `.codex/hooks.json` | Tracked | `AGENTS.md:101`; `docs/briefs/dotfiles-retro.md:9,20` |
| `.github/workflows/ci.yml` | Tracked | `docs/briefs/dotfiles-retro.md:11`; `docs/sessions/2025-11-21-installer-refactoring.md:280`; `docs/sessions/2025-11-21-wezterm-wsl-cross-platform-fixes.md:43,46,401`; `docs/sessions/2025-11-22-tool-versions-cleanup-docs-reorganization.md:75`; `docs/sessions/dotfiles-retro.md:194` |
| `agents/claude-hooks/block-sensitive-commit.sh` | Tracked | `AGENTS.md:87` |
| `agents/claude-hooks/docket-owner.py` | Tracked | `AGENTS.md:63` |
| `agents/claude-hooks/recorded-asks.py` | Tracked | `AGENTS.md:70` |
| `config/btop/btop.conf` | Tracked | `docs/sessions/dotfiles-retro.md:207` |
| `config/ghostty/house.conf` | Tracked | `README.md:116` |
| `config/herdr-app/AGENTS.md` | Absent | `AGENTS.md:46` |
| `config/nvim/.luarc.json` | Absent | `docs/sessions/2025-11-21-wezterm-wsl-cross-platform-fixes.md:409` |
| `config/nvim/lazy-lock.json` | Tracked | `AGENTS.md:39`; `docs/sessions/2025-11-22-macos-unified-keybind-fixes-and-rust-consolidation.md:498` |
| `config/nvim/lua/claude-history/README.md` | Absent | `docs/sessions/2025-11-19-claude-history-multi-pane-ui.md:560`; `docs/sessions/2025-11-19-claude-history-viewer.md:161,201` |
| `config/nvim/lua/claude-history/commands.lua` | Absent | `docs/sessions/2025-11-19-claude-history-multi-pane-ui.md:234,457`; `docs/sessions/2025-11-19-claude-history-viewer.md:41,160` |
| `config/nvim/lua/claude-history/init.lua` | Absent | `docs/sessions/2025-11-19-claude-history-multi-pane-ui.md:179,445,567`; `docs/sessions/2025-11-19-claude-history-viewer.md:24,157` |
| `config/nvim/lua/claude-history/picker.lua` | Absent | `docs/sessions/2025-11-19-claude-history-multi-pane-ui.md:123,438,564–566,569`; `docs/sessions/2025-11-19-claude-history-viewer.md:35,159` |
| `config/nvim/lua/claude-history/tracker.lua` | Absent | `docs/sessions/2025-11-19-claude-history-multi-pane-ui.md:202,452,568`; `docs/sessions/2025-11-19-claude-history-viewer.md:29,158` |
| `config/nvim/lua/config/keymaps.lua` | Tracked | `docs/ROADMAP.md:340,790`; `docs/sessions/2025-01-19-claude-history-tracker.md:133,278`; `docs/sessions/2025-11-19-claude-history-viewer.md:165`; `docs/sessions/2025-11-22-tmux-leader-key-change.md:41,111`; `docs/sessions/2025-11-24-keybindings-cheat-sheet.md:64`; `docs/sessions/2025-11-24-zsh-vi-mode-implementation.md:27` |
| `config/nvim/lua/plugins/blink-cmp.lua` | Tracked | `docs/sessions/2026-06-11-asdf-set-tmux-clipboard-blink-prebuilt.md:66,86` |
| `config/nvim/lua/plugins/claude-code.lua` | Tracked | `docs/sessions/2025-01-19-claude-history-tracker.md:124,277`; `docs/sessions/2025-11-19-claude-history-viewer.md:164` |
| `config/nvim/lua/plugins/conform.lua` | Tracked | `docs/sessions/2025-11-19-elixir-phoenix-setup.md:235`; `docs/sessions/2025-12-03-zig-support-and-completions-fix.md:23,95` |
| `config/nvim/lua/plugins/disable-prosemd.lua` | Tracked | `docs/sessions/2025-11-21-wezterm-consolidation-neovim-nightly-fixes.md:118,141`; `docs/sessions/2025-11-22-dead-code-audit-cleanup.md:155` |
| `config/nvim/lua/plugins/example.lua` | Tracked | `docs/sessions/2025-11-22-dead-code-audit-cleanup.md:144` |
| `config/nvim/lua/plugins/hardtime.lua` | Tracked | `docs/sessions/2025-11-22-macos-unified-keybind-fixes-and-rust-consolidation.md:420` |
| `config/nvim/lua/plugins/lazyvim-overrides.lua` | Tracked | `docs/sessions/2025-11-22-dead-code-audit-cleanup.md:150` |
| `config/nvim/lua/plugins/lspconfig.lua` | Tracked | `docs/sessions/2025-11-19-elixir-phoenix-setup.md:92,230` |
| `config/nvim/lua/plugins/noice.lua` | Tracked | `docs/sessions/2025-11-21-wezterm-consolidation-neovim-nightly-fixes.md:153` |
| `config/nvim/lua/plugins/nvim-lint.lua` | Tracked | `docs/sessions/2025-11-19-elixir-phoenix-setup.md:135,231` |
| `config/nvim/lua/plugins/nvim-treesitter.lua` | Tracked | `docs/sessions/2025-11-21-wezterm-consolidation-neovim-nightly-fixes.md:79,140` |
| `config/nvim/lua/plugins/oil.lua` | Tracked | `docs/sessions/2025-11-24-keybindings-cheat-sheet.md:66` |
| `config/nvim/lua/plugins/snacks.lua` | Tracked | `docs/sessions/2025-11-22-dead-code-audit-cleanup.md:160`; `docs/sessions/2025-11-24-keybindings-cheat-sheet.md:65` |
| `config/nvim/lua/plugins/vim-tmux.lua` | Tracked | `docs/sessions/2025-11-22-dead-code-audit-cleanup.md:177,599` |
| `config/nvim/snippets/elixir.lua` | Absent | `docs/ROADMAP.md:160` |
| `config/nvim/snippets/lua.lua` | Absent | `docs/ROADMAP.md:182` |
| `config/nvim/snippets/ruby.lua` | Absent | `docs/ROADMAP.md:168` |
| `config/nvim/snippets/typescript.lua` | Absent | `docs/ROADMAP.md:175` |
| `config/rubocop/config.yml` | Absent | `docs/sessions/2025-11-21-installer-refactoring.md:168,281` |
| `config/tmux/tmux.conf` | Tracked | `AGENTS.md:18`; `docs/NEXT-STEPS.md:81–82`; `docs/ROADMAP.md:791,1013`; `docs/clipboard-integration-test.md:8,12,100,134`; `docs/sessions/2025-11-21-wezterm-consolidation-neovim-nightly-fixes.md:33,147`; `docs/sessions/2025-11-22-macos-unified-keybind-fixes-and-rust-consolidation.md:55,111`; `docs/sessions/2025-11-22-tmux-leader-key-change.md:28,110,121`; `docs/sessions/2025-11-22-zsh-stty-ctrl-z-fixes.md:68,168,206,220,274`; `docs/sessions/2025-11-23-clipboard-conflict-resolution.md:40,137`; `docs/sessions/2025-11-23-clipboard-plugin-load-order-fix.md:75,188,197–198`; `docs/sessions/2025-11-23-wsl2-clipboard-integration.md:35,47,136`; `docs/sessions/2025-11-23-wsl2-clipboard-paste-fix.md:59,115`; `docs/sessions/2025-11-24-keybindings-cheat-sheet.md:62`; `docs/sessions/2026-06-11-asdf-set-tmux-clipboard-blink-prebuilt.md:39,56,85,96` |
| `config/wezterm/wezterm.lua` | Tracked | `docs/NEXT-STEPS.md:83–84`; `docs/ROADMAP.md:60,792,1014`; `docs/ghostty-integration-plan.md:33`; `docs/sessions/2025-11-21-installer-refactoring.md:279`; `docs/sessions/2025-11-21-wezterm-wsl-cross-platform-fixes.md:112,130,152,178,207,294,312,329,357,405,414`; `docs/sessions/2025-11-22-dead-code-audit-cleanup.md:184`; `docs/sessions/2025-11-22-macos-unified-keybind-fixes-and-rust-consolidation.md:150`; `docs/sessions/2025-11-22-tmux-leader-key-change.md:63,113`; `docs/sessions/2025-11-22-zsh-stty-ctrl-z-fixes.md:211,221`; `docs/sessions/2025-11-23-wsl2-clipboard-integration.md:68,80,140`; `docs/sessions/2025-11-23-wsl2-clipboard-paste-fix.md:119`; `docs/sessions/2025-11-24-keybindings-cheat-sheet.md:63` |
| `config/zsh/brew.zsh` | Tracked | `docs/wsl2-performance-roadmap.md:344` |
| `config/zsh/bun.zsh` | Absent | `docs/sessions/2025-11-22-dead-code-audit-cleanup.md:77` |
| `config/zsh/completions.zsh` | Tracked | `docs/sessions/2025-11-22-build-tool-completions-fix.md:37,76,102,110,131,148,206,362`; `docs/sessions/2025-11-22-fzf-tab-ssh-completion-wsl2-fix.md:266`; `docs/sessions/2025-11-22-zsh-completion-fixes-and-wow-setup.md:52,64,291,302,396`; `docs/sessions/2025-12-03-zig-support-and-completions-fix.md:48,96` |
| `config/zsh/direnv.zsh` | Absent | `docs/sessions/2025-11-22-dead-code-audit-cleanup.md:86` |
| `config/zsh/elixir.zsh` | Tracked | `docs/sessions/2025-11-19-elixir-phoenix-setup.md:164,232,263` |
| `config/zsh/erlang.zsh` | Tracked | `docs/sessions/2025-11-19-elixir-phoenix-setup.md:236` |
| `config/zsh/functions.zsh` | Tracked | `docs/ROADMAP.md:218` |
| `config/zsh/fzf-tab.zsh` | Tracked | `docs/sessions/2025-11-22-dead-code-audit-cleanup.md:499`; `docs/sessions/2025-11-22-fzf-tab-ssh-completion-wsl2-fix.md:106,260`; `docs/sessions/2025-11-22-macos-unified-keybind-fixes-and-rust-consolidation.md:475`; `docs/sessions/2025-11-22-zsh-completion-fixes-and-wow-setup.md:76,81,94,105,146,151,181,189,197,203,303` |
| `config/zsh/fzf.zsh` | Tracked | `docs/wsl2-performance-roadmap.md:345` |
| `config/zsh/histdb.zsh` | Tracked | `docs/sessions/2025-11-24-zsh-vim-navigation-unification.md:305` |
| `config/zsh/keybindings.zsh` | Tracked | `docs/ROADMAP.md:228`; `docs/sessions/2025-11-22-fzf-tab-ssh-completion-wsl2-fix.md:52`; `docs/sessions/2025-11-22-zsh-completion-fixes-and-wow-setup.md:161,171,304`; `docs/sessions/2025-11-24-keybindings-cheat-sheet.md:61`; `docs/sessions/2025-11-24-zsh-vi-mode-implementation.md:21`; `docs/sessions/2025-11-24-zsh-vim-navigation-unification.md:32,301` |
| `config/zsh/nvr.zsh` | Tracked | `docs/sessions/2025-11-22-dead-code-audit-cleanup.md:169,598` |
| `config/zsh/op.zsh` | Absent | `docs/sessions/2025-11-22-macos-unified-keybind-fixes-and-rust-consolidation.md:387` |
| `config/zsh/pnpm.zsh` | Tracked | `docs/sessions/2025-11-22-dead-code-audit-cleanup.md:212` |
| `config/zsh/postgres.zsh` | Tracked | `docs/sessions/2025-11-22-dead-code-audit-cleanup.md:193,603` |
| `config/zsh/settings.zsh` | Tracked | `docs/NEXT-STEPS.md:85`; `docs/ROADMAP.md:1015`; `docs/sessions/2025-11-22-macos-unified-keybind-fixes-and-rust-consolidation.md:69`; `docs/sessions/2025-11-22-tmux-leader-key-change.md:52,112`; `docs/sessions/2025-11-22-zsh-stty-ctrl-z-fixes.md:27,31,219`; `docs/sessions/2025-11-23-wsl2-clipboard-integration.md:91,144,259,352` |
| `config/zsh/yarn.zsh` | Absent | `docs/sessions/2025-11-22-dead-code-audit-cleanup.md:70` |
| `config/zsh/zoxide.zsh` | Tracked | `docs/sessions/2025-11-22-dead-code-audit-cleanup.md:203,604` |
| `docs/2025-01-19-ruby-upgrade-and-cleanup.md` | Absent | `docs/sessions/2025-11-22-tool-versions-cleanup-docs-reorganization.md:102,168` |
| `docs/2025-11-19-elixir-phoenix-setup.md` | Absent | `docs/sessions/2025-11-22-tool-versions-cleanup-docs-reorganization.md:103,169` |
| `docs/INSTALLER_REFACTOR_PLAN.md` | Absent | `docs/sessions/2025-11-22-tool-versions-cleanup-docs-reorganization.md:111,165` |
| `docs/NEXT-STEPS.md` | Tracked | `docs/NEXT-STEPS.md:68` |
| `docs/PROMPT_BUFFER_NAVIGATION_KEYBIND_UNIFICATION.md` | Absent | `docs/sessions/2025-11-24-zsh-vi-mode-implementation.md:79` |
| `docs/README.md` | Tracked | `docs/sessions/2025-11-22-tool-versions-cleanup-docs-reorganization.md:43,148,175,233,256` |
| `docs/ROADMAP.md` | Tracked | `docs/NEXT-STEPS.md:75,152`; `docs/sessions/2025-11-22-tmux-smart-pane-navigation-fix.md:76`; `docs/sessions/2025-11-22-tool-versions-cleanup-docs-reorganization.md:113,173,232,257`; `docs/sessions/2025-11-22-version-13-release-and-cleanup.md:135,228`; `docs/sessions/2025-11-22-zsh-completion-fixes-and-wow-setup.md:316`; `docs/sessions/2025-11-23-wsl2-clipboard-integration.md:153,304`; `docs/wsl2-performance-roadmap.md:574` |
| `docs/baseline-performance.txt` | Absent | `docs/NEXT-STEPS.md:32` |
| `docs/briefs/dotfiles-retro.md` | Tracked | `docs/sessions/dotfiles-retro.md:216` |
| `docs/clipboard-integration-test.md` | Tracked | `docs/NEXT-STEPS.md:67`; `docs/ROADMAP.md:1007,1016`; `docs/sessions/2025-11-23-wsl2-clipboard-integration.md:148,303`; `docs/wsl2-performance-roadmap.md:576` |
| `docs/post_install.md` | Tracked | `docs/sessions/2025-11-22-tool-versions-cleanup-docs-reorganization.md:131,174,234,258` |
| `docs/sessions/2025-01-19-claude-history-tracker.md` | Tracked | `docs/sessions/2025-11-19-claude-history-multi-pane-ui.md:556` |
| `docs/sessions/2025-11-19-claude-history-multi-pane-ui.md` | Tracked | `docs/sessions/2025-11-19-claude-history-multi-pane-ui.md:464` |
| `docs/sessions/2025-11-19-claude-history-viewer.md` | Tracked | `docs/sessions/2025-11-19-claude-history-multi-pane-ui.md:555` |
| `docs/sessions/2025-11-20-wsl2-ubuntu-installation.md` | Tracked | `docs/sessions/2025-11-20-wsl2-ubuntu-installation.md:350`; `docs/sessions/2025-11-23-wsl2-clipboard-integration.md:305`; `docs/sessions/2025-11-23-wsl2-clipboard-paste-fix.md:200`; `docs/wsl2-performance-roadmap.md:575` |
| `docs/sessions/2025-11-21-installer-refactoring.md` | Tracked | `docs/ROADMAP.md:850`; `installer/README.md:171` |
| `docs/sessions/2025-11-21-wezterm-consolidation-neovim-nightly-fixes.md` | Tracked | `docs/sessions/2025-11-21-wezterm-consolidation-neovim-nightly-fixes.md:142` |
| `docs/sessions/2025-11-21-wezterm-wsl-cross-platform-fixes.md` | Tracked | `docs/sessions/2025-11-23-wsl2-clipboard-integration.md:306`; `docs/sessions/2025-11-23-wsl2-clipboard-paste-fix.md:201` |
| `docs/sessions/2025-11-22-build-tool-completions-fix.md` | Tracked | `docs/sessions/2025-11-22-build-tool-completions-fix.md:221` |
| `docs/sessions/2025-11-22-macos-unified-keybind-fixes-and-rust-consolidation.md` | Tracked | `docs/sessions/2025-11-22-tmux-smart-pane-navigation-fix.md:80` |
| `docs/sessions/2025-11-22-tmux-leader-key-change.md` | Tracked | `docs/ROADMAP.md:689`; `docs/sessions/2025-11-22-zsh-stty-ctrl-z-fixes.md:226` |
| `docs/sessions/2025-11-23-wsl2-clipboard-integration.md` | Tracked | `docs/NEXT-STEPS.md:65,150`; `docs/sessions/2025-11-23-wsl2-clipboard-integration.md:156`; `docs/sessions/2025-11-23-wsl2-clipboard-paste-fix.md:195`; `docs/sessions/2026-06-11-asdf-set-tmux-clipboard-blink-prebuilt.md:111`; `docs/wsl2-performance-roadmap.md:28,573` |
| `docs/sessions/2025-11-23-wsl2-clipboard-paste-fix.md` | Tracked | `docs/sessions/2025-11-23-wsl2-clipboard-paste-fix.md:125` |
| `docs/sessions/2025-11-24-zsh-vi-mode-testing-audit.md` | Absent | `docs/sessions/2025-11-24-zsh-vi-mode-implementation.md:80` |
| `docs/sessions/2025-12-03-zig-support-and-completions-fix.md` | Tracked | `docs/sessions/2026-06-11-asdf-set-tmux-clipboard-blink-prebuilt.md:110` |
| `docs/sessions/dotfiles-retro.md` | Tracked | `docs/briefs/dotfiles-retro.md:31` |
| `docs/specs/herdr-workspace.md` | Tracked | `docs/specs/herdr-workspace.design.md:3` |
| `docs/wsl2-performance-roadmap.md` | Tracked | `docs/NEXT-STEPS.md:27,42,47,66,102,151`; `docs/ROADMAP.md:1023,1038` |
| `installer/README.md` | Tracked | `AGENTS.md:107`; `README.md:230`; `docs/ROADMAP.md:913`; `docs/sessions/2025-11-21-installer-refactoring.md:18,184,195,234`; `docs/sessions/2025-11-22-macos-unified-keybind-fixes-and-rust-consolidation.md:439` |
| `installer/bootstrap.sh` | Absent | `docs/ROADMAP.md:903` |
| `installer/debian-setup.sh` | Absent | `docs/ROADMAP.md:861`; `docs/sessions/2025-11-21-installer-refactoring.md:89`; `docs/sessions/2025-11-21-readme-audit.md:32` |
| `installer/gitconfig_installer.sh` | Absent | `docs/sessions/2025-11-21-installer-refactoring.md:272` |
| `installer/lib/detect-os.sh` | Tracked | `AGENTS.md:24`; `docs/sessions/2025-11-21-installer-refactoring.md:133,274` |
| `installer/lib/gitconfig.sh` | Absent | `docs/sessions/2025-11-21-installer-refactoring.md:272`; `docs/sessions/2025-11-22-dead-code-audit-cleanup.md:448` |
| `installer/lib/shared.sh` | Tracked | `docs/sessions/2025-11-21-installer-refactoring.md:222,238,271`; `docs/sessions/2025-11-22-dead-code-audit-cleanup.md:291,406`; `docs/sessions/2025-11-22-macos-unified-keybind-fixes-and-rust-consolidation.md:487` |
| `installer/lib/title.txt` | Absent | `docs/ROADMAP.md:896`; `docs/sessions/2025-11-21-installer-refactoring.md:249,273`; `docs/sessions/2025-11-22-dead-code-audit-cleanup.md:453` |
| `installer/mac-setup.sh` | Absent | `docs/sessions/2025-11-21-installer-refactoring.md:269` |
| `installer/platforms/darwin.sh` | Tracked | `docs/sessions/2025-11-21-installer-refactoring.md:223,239,269`; `docs/sessions/2025-11-22-macos-unified-keybind-fixes-and-rust-consolidation.md:488`; `docs/sessions/2025-11-22-version-13-release-and-cleanup.md:50,87,222` |
| `installer/platforms/ubuntu.sh` | Tracked | `docs/sessions/2025-11-21-installer-refactoring.md:224,240,270`; `docs/sessions/2025-11-21-readme-audit.md:37`; `docs/sessions/2025-11-22-macos-unified-keybind-fixes-and-rust-consolidation.md:489`; `docs/sessions/2025-11-22-version-13-release-and-cleanup.md:108,223` |
| `installer/request.rb` | Absent | `docs/sessions/2025-11-21-installer-refactoring.md:46,71,77` |
| `installer/shared.sh` | Absent | `docs/sessions/2025-01-19-ruby-upgrade-and-cleanup.md:64,84,111,123`; `docs/sessions/2025-11-20-wsl2-ubuntu-installation.md:40,66,70,97,328,354`; `docs/sessions/2025-11-21-installer-refactoring.md:271` |
| `installer/string.rb` | Absent | `docs/sessions/2025-11-21-installer-refactoring.md:45,70,78` |
| `installer/title.txt` | Absent | `docs/sessions/2025-11-21-installer-refactoring.md:273` |
| `installer/ubuntu-setup.sh` | Absent | `docs/sessions/2025-11-20-wsl2-ubuntu-installation.md:22,31,80,83,349`; `docs/sessions/2025-11-21-installer-refactoring.md:270`; `docs/sessions/2025-11-21-readme-audit.md:32` |
| `scripts/banner.sh` | Tracked | `docs/sessions/2025-11-22-macos-unified-keybind-fixes-and-rust-consolidation.md:411` |
| `scripts/benchmark-wsl2.sh` | Absent | `docs/NEXT-STEPS.md:26,31`; `docs/ROADMAP.md:1039`; `docs/wsl2-performance-roadmap.md:95` |
| `scripts/profile-completion.zsh` | Tracked | `AGENTS.md:56`; `docs/sessions/2025-11-22-build-tool-completions-fix.md:298`; `docs/sessions/2025-11-22-zsh-completion-fixes-and-wow-setup.md:287,313`; `docs/sessions/dotfiles-retro.md:107` |
| `scripts/term.sh` | Tracked | `docs/sessions/2025-11-21-wezterm-consolidation-neovim-nightly-fixes.md:32,148` |
| `scripts/tmux-smart-select-pane.sh` | Tracked | `docs/ROADMAP.md:797`; `docs/sessions/2025-11-22-tmux-smart-pane-navigation-fix.md:15,42,75`; `docs/sessions/2025-11-22-zsh-stty-ctrl-z-fixes.md:153,223`; `docs/sessions/dotfiles-retro.md:110–111` |
| `taskfiles/apt.yml` | Tracked | `README.md:105,121`; `docs/sessions/2025-11-22-dead-code-audit-cleanup.md:440`; `docs/sessions/2025-11-22-version-13-release-and-cleanup.md:83,116,224`; `docs/sessions/2025-11-22-zsh-completion-fixes-and-wow-setup.md:271,278,306` |
| `taskfiles/asdf.yml` | Tracked | `docs/sessions/2025-01-19-ruby-upgrade-and-cleanup.md:112`; `docs/sessions/2025-11-20-wsl2-ubuntu-installation.md:105,108,355`; `docs/sessions/2025-11-22-macos-unified-keybind-fixes-and-rust-consolidation.md:227,250` |
| `taskfiles/ci.yml` | Tracked | `docs/sessions/2025-11-22-tool-versions-cleanup-docs-reorganization.md:76` |
| `taskfiles/completions.yml` | Tracked | `docs/sessions/2025-01-19-ruby-upgrade-and-cleanup.md:48,114,125`; `docs/sessions/2025-11-22-build-tool-completions-fix.md:122,132,212`; `docs/sessions/2025-12-03-zig-support-and-completions-fix.md:52,97` |
| `taskfiles/darwin.yml` | Tracked | `docs/sessions/2025-11-22-macos-unified-keybind-fixes-and-rust-consolidation.md:394`; `docs/sessions/2025-11-22-version-13-release-and-cleanup.md:84,225` |
| `taskfiles/dotfiles.yml` | Tracked | `docs/briefs/dotfiles-retro.md:3`; `docs/ghostty-integration-plan.md:26`; `docs/sessions/2025-11-21-airmux-installation-setup.md:80,117,189`; `docs/sessions/2025-11-21-installer-refactoring.md:53,199,237`; `docs/sessions/2025-11-21-wezterm-wsl-cross-platform-fixes.md:75,404`; `docs/sessions/2025-11-22-macos-unified-keybind-fixes-and-rust-consolidation.md:307,330`; `docs/sessions/2025-11-22-version-13-release-and-cleanup.md:109,226`; `docs/sessions/dotfiles-retro.md:58` |
| `taskfiles/elixir.yml` | Tracked | `docs/sessions/2025-11-22-dead-code-audit-cleanup.md:382`; `docs/sessions/2025-11-22-macos-unified-keybind-fixes-and-rust-consolidation.md:233`; `docs/sessions/2025-12-03-zig-support-and-completions-fix.md:36,103`; `docs/sessions/2026-06-11-asdf-set-tmux-clipboard-blink-prebuilt.md:29` |
| `taskfiles/erlang.yml` | Tracked | `docs/sessions/2025-11-22-dead-code-audit-cleanup.md:365`; `docs/sessions/2025-11-22-macos-unified-keybind-fixes-and-rust-consolidation.md:234`; `docs/sessions/2025-12-03-zig-support-and-completions-fix.md:37,104`; `docs/sessions/2026-06-11-asdf-set-tmux-clipboard-blink-prebuilt.md:30` |
| `taskfiles/fonts.yml` | Tracked | `docs/sessions/2025-11-21-installer-refactoring.md:50` |
| `taskfiles/ghostty.yml` | Absent | `docs/ghostty-integration-plan.md:53` |
| `taskfiles/go.yml` | Tracked | `docs/sessions/2025-11-21-airmux-installation-setup.md:191`; `docs/sessions/2025-11-22-dead-code-audit-cleanup.md:224`; `docs/sessions/2025-11-22-macos-unified-keybind-fixes-and-rust-consolidation.md:232`; `docs/sessions/2025-12-03-zig-support-and-completions-fix.md:32,99`; `docs/sessions/2026-06-11-asdf-set-tmux-clipboard-blink-prebuilt.md:25` |
| `taskfiles/hub.yml` | Absent | `docs/sessions/dotfiles-retro.md:110` |
| `taskfiles/mac.yml` | Absent | `docs/sessions/2025-11-22-version-13-release-and-cleanup.md:84,225` |
| `taskfiles/mise.yml` | Tracked | `docs/sessions/2025-01-19-ruby-upgrade-and-cleanup.md:112` |
| `taskfiles/neovim.yml` | Absent | `docs/sessions/2025-11-21-erlang-lsp-neovim-architecture-fix.md:272` |
| `taskfiles/node.yml` | Tracked | `docs/sessions/2025-11-22-macos-unified-keybind-fixes-and-rust-consolidation.md:231`; `docs/sessions/2025-12-03-zig-support-and-completions-fix.md:33,100`; `docs/sessions/2026-06-11-asdf-set-tmux-clipboard-blink-prebuilt.md:26` |
| `taskfiles/pacman.yml` | Tracked | `README.md:110,122` |
| `taskfiles/python.yml` | Tracked | `docs/sessions/2025-11-22-macos-unified-keybind-fixes-and-rust-consolidation.md:230`; `docs/sessions/2025-12-03-zig-support-and-completions-fix.md:34,101`; `docs/sessions/2026-06-11-asdf-set-tmux-clipboard-blink-prebuilt.md:27` |
| `taskfiles/ruby.yml` | Tracked | `docs/sessions/2025-11-22-dead-code-audit-cleanup.md:322`; `docs/sessions/2025-11-22-macos-unified-keybind-fixes-and-rust-consolidation.md:229`; `docs/sessions/2025-12-03-zig-support-and-completions-fix.md:35,102`; `docs/sessions/2026-06-11-asdf-set-tmux-clipboard-blink-prebuilt.md:28` |
| `taskfiles/rust.yml` | Tracked | `docs/sessions/2025-11-21-airmux-installation-setup.md:190`; `docs/sessions/2025-11-22-macos-unified-keybind-fixes-and-rust-consolidation.md:192,228,287`; `docs/sessions/2025-12-03-zig-support-and-completions-fix.md:31,98`; `docs/sessions/2026-06-11-asdf-set-tmux-clipboard-blink-prebuilt.md:24` |
| `taskfiles/tmux.yml` | Tracked | `docs/sessions/2025-11-21-airmux-installation-setup.md:30,116,188`; `docs/sessions/2025-11-22-macos-unified-keybind-fixes-and-rust-consolidation.md:235,281,300` |
| `taskfiles/ubuntu.yml` | Absent | `docs/sessions/2025-11-22-tmux-leader-key-change.md:141`; `docs/sessions/2025-11-22-version-13-release-and-cleanup.md:83,224`; `docs/sessions/2025-11-22-zsh-stty-ctrl-z-fixes.md:117,222` |
| `taskfiles/wezterm.yml` | Tracked | `docs/sessions/2025-11-21-wezterm-wsl-cross-platform-fixes.md:66,71,313,408` |
| `taskfiles/zig.yml` | Tracked | `docs/sessions/2025-12-03-zig-support-and-completions-fix.md:13,38,93`; `docs/sessions/2026-06-11-asdf-set-tmux-clipboard-blink-prebuilt.md:31` |

Local Markdown links and relative image sources: 32 checked, 5 unresolved (anchors not tested).

- `docs/sessions/2025-11-21-readme-audit.md:32` → `docs/sessions/installer/ubuntu-setup.sh`
- `docs/sessions/2025-11-21-readme-audit.md:32` → `docs/sessions/installer/debian-setup.sh`
- `docs/sessions/2025-11-21-readme-audit.md:37` → `docs/sessions/installer/platforms/ubuntu.sh`
- `docs/sessions/2025-11-21-readme-audit.md:92` → `docs/sessions/screenshot.png`
- `docs/sessions/2025-11-22-tool-versions-cleanup-docs-reorganization.md:271` → `docs/sessions/sessions/2025-01-19-ruby-upgrade-and-cleanup.md`

## Evidence: reference index

One entry per file and category, inclusive line ranges. Case-insensitive, comments and examples included. WSL includes WSLg and WSL2. Windows includes ambiguous plural windows (tabs too), Win32/64, PowerShell, WinGet, Windows clipboard executables and drive-mount markers. Beads and standalone bd are separate. tmux includes airmux, mux, TPM, tmuxinator and explicit prefix sequences. The main workflow claims are README.md:34–40,65–86,238; KEYBINDINGS.md:7–24,64–116,365–370; docs/NEXT-STEPS.md:126–146 and the old state in docs/specs/herdr-workspace.design.md:15–35. An optional binding, warning or historical mention does not imply a default.


### Scoped documents

- `.agents/skills/beads/SKILL.md`: Beads name,2–3,6,8,18,26,62,64,76; bd 3,15,21,26,33–35,41,47,53,59,77–79
- `.agents/skills/beads/agents/openai.yaml`: Beads name,2,4; bd 3
- `.codex/hooks.json`: Beads 8,20,32,44; bd 7,19,31,43
- `AGENTS.md`: WSL 4; Windows 4; Beads 99,101; bd 101; asdf 3,29; foreman 49,112; tmux 3,18,27
- `KEYBINDINGS.md`: WSL 102; Windows 84,92,102,195,197,199,201; tmux 3,11,64,72–73,77,79,81–82,88,90–91,109–110,112–113,367; tmux section 64–116; comparison 7–24
- `README.md`: WSL 32,58–59,103,225; asdf 40,112,130; tmux 36,38,45,67,69,114,131,238
- `agents/dev-root/AGENTS.md`: WSL 44; Windows 48; bd 33; foreman 33,59
- `docs/NEXT-STEPS.md`: WSL 1,26–27,31–32,42,47,51,65–66,74,96,102,108,117,120,150–151; Windows 10,108,128,139,141; tmux 10,81–82,114,128,139
- `docs/README.md`: WSL 44,46,48,61–62; Windows 46,48; asdf 75; tmux 25–26,39–40,47
- `docs/ROADMAP.md`: WSL 24,26,55–56,98,267,992,994,1023,1028,1038–1040; Windows 43,267,649,774,999–1000,1003–1005,1010–1011; tmux 35,37,268,464,469,472–473,475–476,487,493–494,647,649–650,652,655–656,660–661,663,666,673,679,684,689,707–711,758,764,784–785,791,795,797,803,808–814,816,953,959,969,983–984,999,1003–1005,1010–1011,1013,1082,1109,1121,1133,1139
- `docs/briefs/dotfiles-retro.md`: WSL 10; Windows 8; Beads 8–10,16–17,19–20; bd 16–17; asdf 15,27; tmux 1,10
- `docs/clipboard-integration-test.md`: WSL 1,4,10,12–14,103,121,126,146; Windows 14,33,42,50,56,59,63,65–67,69,90–94,104,108,110,126,141; tmux 8,12,24–25,27,29–30,33,41,54,59,61,64–65,69,89,94,98–100,105,108,110,113,134,145
- `docs/ghostty-integration-plan.md`: WSL 8,14–16,21–22,30,53,62,68; Windows 8,14,16–19,22,24,62; tmux 4,13,63
- `docs/sessions/2025-01-19-ruby-upgrade-and-cleanup.md`: asdf 7,12,33,38,40–43,56,59,69–70,73–74,79,89,109,112,137–138
- `docs/sessions/2025-11-19-claude-history-multi-pane-ui.md`: Windows 44,394,398
- `docs/sessions/2025-11-19-elixir-phoenix-setup.md`: WSL 407; Windows 407; asdf 53–54,243,309,415–416
- `docs/sessions/2025-11-20-wsl2-ubuntu-installation.md`: WSL name,1,4,11,161,165,167,169,190,200,202,205,212,341,350,378,383,387; Windows 4,196,203,206,386,392; asdf 40,61,63,66–67,101,103,105,108,129,131,133,135–139,144,154,157,195,225–226,240,329,337,354–355,365; tmux 194,243,368
- `docs/sessions/2025-11-21-airmux-installation-setup.md`: WSL 182; asdf 24,50–52,54,126,159,200,220–221; tmux name,1,4,8,10,12,14,16–17,30,32,35–36,38,40–41,45,56–58,60–61,65–67,69,76,82,86–87,93–94,98,107,116–117,121–122,125,133–134,136–137,144,148,151,153–154,160–162,164,171–172,176,178,188,195,198,205–206,209,212,226
- `docs/sessions/2025-11-21-erlang-lsp-neovim-architecture-fix.md`: asdf 25,32,53,90,190–191,220,228,250,294–295,299; tmux 79
- `docs/sessions/2025-11-21-installer-refactoring.md`: asdf 51,206,222
- `docs/sessions/2025-11-21-readme-audit.md`: WSL 54; tmux 136,181
- `docs/sessions/2025-11-21-tmux-escape-sequences-ssh-context.md`: WSL 160,174; tmux name,1,4,9,15,21,59–60,62–64,137–138,214,216–219,250
- `docs/sessions/2025-11-21-wezterm-consolidation-neovim-nightly-fixes.md`: WSL 12,167; Windows 42; tmux 33,147
- `docs/sessions/2025-11-21-wezterm-wsl-cross-platform-fixes.md`: WSL name,1,4,11,55,57,61,67,91,97–98,100,105,222–224,302,304,307–308,365–366,372,374,389–390,408,435,441,467,471,473,475,481; Windows 4,11,55,57,60–62,65,67,87,91,96,138,142,188,199,218,224,234,245,366,372,408,440–441,451,469–472,475
- `docs/sessions/2025-11-22-build-tool-completions-fix.md`: WSL 266; asdf 111–112,114,144,274–276,294,327
- `docs/sessions/2025-11-22-dead-code-audit-cleanup.md`: Windows 484; asdf 296,299,301,327,329–331,370,374,387,410,412–413,416,422–423,425–428,435,442,444,467; tmux 45–46,48,173,177,228–229,236,467,599
- `docs/sessions/2025-11-22-fzf-tab-ssh-completion-wsl2-fix.md`: WSL name,1,5,9,14,83,158,201,282,292,298,300,304,350; Windows 83,217,272,282,303–306
- `docs/sessions/2025-11-22-macos-unified-keybind-fixes-and-rust-consolidation.md`: WSL 25,80; Windows 89,158; asdf 9,16,211,215,218,224,227,239,242,245,248,250,254,257,261,263–264,270,275,297,540,556–557,567,576; tmux 12–13,17,21,25,29,33,51,55,57,72,83,85,89,95–97,101,103,111,113,116,122,128,133,138,235,277,281,285,296,300,302–304,309,318,368–370,509,514,534,543,553–554,558,564–565
- `docs/sessions/2025-11-22-tmux-leader-key-change.md`: WSL 141,146; Windows 9; tmux name,1,9,13,19,26,28,30,33,55,78,95,102,110,117,121–122,126,135–136,138,141,145
- `docs/sessions/2025-11-22-tmux-smart-pane-navigation-fix.md`: tmux name,1,11,15,38,42,47,52,63,75,80,94,101,117
- `docs/sessions/2025-11-22-tool-versions-cleanup-docs-reorganization.md`: WSL 153,155,270; asdf 85,239; tmux 29,31,87,89,93,95,152,164
- `docs/sessions/2025-11-22-version-13-release-and-cleanup.md`: WSL 72,120,176; asdf 178; tmux 141,146,177–178,183,269
- `docs/sessions/2025-11-22-zsh-completion-fixes-and-wow-setup.md`: WSL 267,366,495; tmux 316,419,494
- `docs/sessions/2025-11-22-zsh-stty-ctrl-z-fixes.md`: WSL 102,106,130,258,265; Windows 235; tmux 1,5,9,11,27,34,49,58,62,66,68,70,74,81,87–88,95,98,100,106,113,131,138,143,153,160,168,171,173–176,189,195,206,215,220,223–224,226,233,236,238,243,245,249,251,256–257,259–260,264,270,272,274
- `docs/sessions/2025-11-23-clipboard-conflict-resolution.md`: WSL 4,25–26,30,75,77,117,163,191–192,210; Windows 4,25,79–80,86,102,106–107,111,113–114,130,146–147,153,163,165,191,202; tmux 5,15,19,24,40,43,48,57,62–64,86,90,92,102,104,111,117,126,129,137,139,147–148,152,154,185,200,211,218–220
- `docs/sessions/2025-11-23-clipboard-plugin-load-order-fix.md`: WSL 6,11,21,34,71,95,114,117,122,128,132,149–152,206,220; Windows 13,21,24,52,95–96,103–105,117,124,143–144,207,227; tmux 11,13–15,21,29,32,36,39,43,48,51,53,57,71,75,79,81,84,86–88,93,96,99,111,113,117–118,123,129–130,136,139,142,153,159–162,172,182,185,188,191–192,197–198,204,206–207,209,216,220,222,224,226,235,241–243
- `docs/sessions/2025-11-23-wsl2-clipboard-integration.md`: WSL name,1,4,12,28,37,49,52,63–64,156,164,166,170,189,221,276–277,297,305–306,312,365,393,401; Windows 4–5,12,19–20,25,52,54–56,64,74,108,118,120,170,172,178–180,185–186,214,216,218,221–224,275–277,280,294,336,340,366,389–390; tmux 5,12,19–20,25,27,35,37,40,47,50,108,120,129,136,176–177,189,214,216,226,238,240,242,247,316,322,334,339–340,345,366,389–390,392
- `docs/sessions/2025-11-23-wsl2-clipboard-paste-fix.md`: WSL name,1,4,32,57,76,91,93,117,125,156,167,179,187–188,195,200–201,209,250,253,272,304; Windows 4–5,12,19–20,25,33,49,76–77,82–84,93,101–103,145–147,152–153,155,159,167,179,188–189,208,210,214,226,239,257,268–270; tmux 5,12,19–22,25,35,40,44,46–48,51,59,63,74,94,100–102,105–106,115,144,157,167,183–185,189,214,218,226,239,242,251,254,260,268–269,271,283,292,298
- `docs/sessions/2025-11-24-keybindings-cheat-sheet.md`: tmux 10,19,29,62
- `docs/sessions/2025-11-24-vim-usage-analysis.md`: WSL 74; Windows 74
- `docs/sessions/2025-11-24-zsh-vi-mode-implementation.md`: tmux 86
- `docs/sessions/2025-11-24-zsh-vim-navigation-unification.md`: WSL 395; tmux 23,85,87,93,112,246,347,393
- `docs/sessions/2025-12-03-zig-support-and-completions-fix.md`: asdf 14,26,28,30,58,60
- `docs/sessions/2026-06-11-asdf-set-tmux-clipboard-blink-prebuilt.md`: WSL 11,39,41,54,111; Windows 39,46–47; asdf name,1,10,12,16,18,20,22,33,72,80,84,91,93,109–110; tmux name,1,11,35,37,39,41,43,54,56,85,95–97
- `docs/sessions/dotfiles-retro.md`: Windows 151,170; Beads 1,27,33–34,36,39–40,42–43,47,52,55,57,59,71,74,76,79,88,92,95,98,100,108–109,152,184,188; bd 4,29,31,33–34,36,38,41–42,47,49,74,109,186,188–189,218,221; asdf 13–20,24,220; tmux 110–111,183
- `docs/specs/herdr-workspace.design.md`: tmux 18,22
- `docs/specs/herdr-workspace.md`: WSL 29; Windows 17; Beads 31; foreman 12,16,24–25,27,34,38,40,76,108,171,179–183,203; tmux 11–12,17,19,28,30,62,72,76–77,107,111,157,171,180,182,189
- `docs/wsl2-performance-roadmap.md`: WSL name,1,3,11,28,95,98,127,133–134,144–146,150,153–155,157,171,197,217,221,223,226–228,248,371–372,389,446,450–451,473,488–490,492–493,504–505,523,525,528–530,534,541–542,545–546,550–551,559,565–566,573,575,586,588,590; Windows 3,23–24,144,147,177,216,236,245,262,488,504,523,525,541–542,545,549,558,566; asdf 358; tmux 23–24,64,402,430
- `installer/README.md`: WSL 79; asdf 14,20,37,59–60,137,161; tmux 37,58

### Additional tracked implementation and configuration

Supplement only. Excludes build, question, ticket and research records, generated changelog, symlinks and binary contents. “name” denotes a filename match.

- `.airmux.yml`: Windows 9; tmux name,11
- `.gitignore`: Beads 32,35–36; bd 32
- `Brewfile`: tmux 130,132–134,139
- `Brewfile.lock.json`: asdf 15; tmux 10,116–117,136
- `Taskfile.dist.yml`: asdf 22,24,164,210,232–234,237,239,242; tmux 79,81,313
- `agents/claude-hooks/block-sensitive-commit.sh`: Windows 94
- `aliases`: tmux 230–231
- `asdfrc`: asdf name
- `config/ghostty/house.conf`: Windows 12
- `config/hammerspoon/Spoons/EmmyLua.spoon/annotations/hs.application.lua`: Windows 9,12,17,19,28,32,35,141,219,358,548,553,565,575,582
- `config/hammerspoon/Spoons/EmmyLua.spoon/annotations/hs.axuielement.lua`: Windows 4
- `config/hammerspoon/Spoons/EmmyLua.spoon/annotations/hs.canvas.lua`: Windows 197,201–202,208,273,276,497,507,718,787,789,823–824,829,834,844,846,863
- `config/hammerspoon/Spoons/EmmyLua.spoon/annotations/hs.chooser.lua`: Windows 189
- `config/hammerspoon/Spoons/EmmyLua.spoon/annotations/hs.doc.lua`: Windows 21–22,24
- `config/hammerspoon/Spoons/EmmyLua.spoon/annotations/hs.drawing.lua`: Windows 65,68,74,86,89,366,530,742,744,762
- `config/hammerspoon/Spoons/EmmyLua.spoon/annotations/hs.expose.lua`: Windows 10,16–17,23,29–30,32,54,70,75,78–79,87,99,105,131,137–139,142,149–150,152–153
- `config/hammerspoon/Spoons/EmmyLua.spoon/annotations/hs.grid.lua`: Windows 4,9,191,263,266,277,285–286,290,306,310,329
- `config/hammerspoon/Spoons/EmmyLua.spoon/annotations/hs.hints.lua`: Windows 23,37,39,45,48–49
- `config/hammerspoon/Spoons/EmmyLua.spoon/annotations/hs.image.lua`: Windows 66,221
- `config/hammerspoon/Spoons/EmmyLua.spoon/annotations/hs.layout.lua`: Windows 6,11,14,33,36,38,43
- `config/hammerspoon/Spoons/EmmyLua.spoon/annotations/hs.mjomatic.lua`: Windows 9,22; tmux 4
- `config/hammerspoon/Spoons/EmmyLua.spoon/annotations/hs.screen.lua`: Windows 8
- `config/hammerspoon/Spoons/EmmyLua.spoon/annotations/hs.spaces.lua`: Windows 175,273,300,312,318,322–323,327,340–342
- `config/hammerspoon/Spoons/EmmyLua.spoon/annotations/hs.tabs.lua`: Windows 4,9,37,41
- `config/hammerspoon/Spoons/EmmyLua.spoon/annotations/hs.uielement.watcher.lua`: Windows 4,28
- `config/hammerspoon/Spoons/EmmyLua.spoon/annotations/hs.webview.lua`: Windows 51,54,61–62,136,139,179,185,207,220,226,335–338,450,483,488,560,625,740,872,891,902
- `config/hammerspoon/Spoons/EmmyLua.spoon/annotations/hs.webview.toolbar.lua`: Windows 6,8,294
- `config/hammerspoon/Spoons/EmmyLua.spoon/annotations/hs.webview.usercontent.lua`: Windows 30
- `config/hammerspoon/Spoons/EmmyLua.spoon/annotations/hs.window.filter.lua`: Windows 4,10–11,13,21–22,25,34,37–38,40,42–43,48,54,88,90,96–97,104,108,148,168,175,184,191,200,207,209,216,222,226,228–229,231–233,236,241,254,264,266,272,278,283,330,334,355,378,382–386,388,390–391,393–397,408–409,411,422,425,435,509,522,525,528,531,537,545,552,568,631,662,666–669,671,675–676,680,683,686,688,692–693,697,700,703,705,709–710,714,717,720,722,726–727,730,733,735
- `config/hammerspoon/Spoons/EmmyLua.spoon/annotations/hs.window.highlight.lua`: Windows 6–9,25,29,82,84,86
- `config/hammerspoon/Spoons/EmmyLua.spoon/annotations/hs.window.layout.lua`: Windows 11,15,17,21,25–29,31,33–34,41–43,45,56,58–60,64,86,219
- `config/hammerspoon/Spoons/EmmyLua.spoon/annotations/hs.window.lua`: Windows 4,12,18,21,23,25,29,32–35,38–39,41,107,109,113,174,177,184–186,189,194,197,204–206,209,214,217,224–226,229,234,237,244–246,249,267,295,301,303,355,362,369,397,403,405,507,513,515,523,525,527,533,535,566,579–580,598–599,601,691,705,770,804,810,812,814,817–819,822,825,827,829,832–834,837,840,842,844,847–849,852,855,857,859,862–864,867,870,872
- `config/hammerspoon/Spoons/EmmyLua.spoon/annotations/hs.window.switcher.lua`: Windows 9–11,26,109
- `config/hammerspoon/Spoons/EmmyLua.spoon/annotations/hs.window.tiling.lua`: Windows 9,11,17,20–25,31–35
- `config/hammerspoon/Spoons/WindowLayoutMode.spoon/init.lua`: Windows 13,124–125,131,268–272
- `config/herdr-app/AGENTS.local.md`: tmux 3
- `config/herdr-app/mods/copy/main.js`: tmux 1
- `config/herdr-app/mods/leader/main.js`: tmux 1,3
- `config/herdr/config.toml`: Windows 10,59,91; tmux 1–2,5,9,24–26,29,32–36,44–47,56–57,60–65,72–76,81,85,100
- `config/nvim/lazy-lock.json`: tmux 70
- `config/nvim/lua/config/keymaps.lua`: Windows 129,161,166–167; tmux 65,68,70,133,140,147,154,163
- `config/nvim/lua/config/options.lua`: asdf 8
- `config/nvim/lua/config/tmux_resizer.lua`: Windows 46,48,51,55; tmux name,1–2,12–14,17–20,23–26,29–31,35,60,81–82,89,98–99,106–107,113–114,121–122,129–130,137–138
- `config/nvim/lua/plugins/avante.lua`: Windows 62,88,109
- `config/nvim/lua/plugins/lspconfig.lua`: asdf 22–23,27
- `config/nvim/lua/plugins/vim-tmux.lua`: tmux name,1,4
- `config/starship/starship.toml`: Windows 61
- `config/tmux/.gitignore`: tmux name
- `config/tmux/tmux.conf`: WSL 293; Windows 117,160,163,181–182,294–295,300–301; tmux name,19,21,26,35–36,49–52,55,62,67–69,75,97,106,125,131,139,142,145,148,151,170,176,192,218,233–234,238–243,245–246,249,252,256,258,273,278,281–283,285–286,291,294–295,297
- `config/wezterm/wezterm.lua`: WSL 3,216–217,219–220,222–223,227–228; Windows 3,12,33,42–43,58,205–206,215–216,222,599; tmux 254,282,359,379,391,399,406,413,432,497
- `config/yamllint/config`: tmux 5
- `config/zsh/asdf.zsh`: asdf name,1–2,5,7–8,10,13–14,16
- `config/zsh/completions.zsh`: asdf 13–14,16–17,19
- `config/zsh/editor.zsh`: tmux 5–6
- `config/zsh/functions.zsh`: asdf 103,107,110; tmux 18,57,126,148
- `config/zsh/mise.zsh`: asdf 4–6
- `config/zsh/nvr.zsh`: tmux 3–4,23–24,26–27,36
- `config/zsh/settings.zsh`: tmux 1
- `config/zsh/tmux.zsh`: tmux name,2,4–6,9
- `dprint.json`: Beads 52–53; tmux 43–44
- `installer/lib/shared.sh`: asdf 33–34,36–37,45–46,51–53,56–57; tmux 18,24,26,28
- `installer/platforms/omarchy.sh`: tmux 13
- `installer/platforms/ubuntu.sh`: WSL 14
- `renovate.json`: asdf 6
- `screenshot-wsl2.png`: WSL name
- `scripts/term.sh`: tmux 9
- `scripts/tmux-smart-select-pane.sh`: tmux name,2–3,11–13,21,31,40,52,54–55
- `taskfiles/apt.yml`: tmux 84
- `taskfiles/asdf.yml`: asdf name,6,10,12,17,19,24,33,38–40,45,51,54,57,61,63–64,70,76,82
- `taskfiles/dotfiles.yml`: bd 308; asdf 15,51–52,119–120,156; foreman 308; tmux 20,60–61,131,166,245
- `taskfiles/elixir.yml`: asdf 6,8–10
- `taskfiles/erlang.yml`: asdf 6,8–10,15–17,22
- `taskfiles/fonts.yml`: WSL 41; Windows 41
- `taskfiles/go.yml`: asdf 6,8–10
- `taskfiles/mise.yml`: asdf 5
- `taskfiles/node.yml`: asdf 6,8–10
- `taskfiles/pacman.yml`: tmux 6
- `taskfiles/python.yml`: asdf 6,8–10
- `taskfiles/ruby.yml`: asdf 6,8–10
- `taskfiles/rust.yml`: asdf 6,8–10,34; tmux 33
- `taskfiles/tmux.yml`: tmux name,6,10,12,14,16,18,22,24,29,32,34,43,45,52,54,63
- `taskfiles/wezterm.yml`: WSL 11,13,17–18,22; Windows 11,18,26–27,29–30,34,38,40–41,43
- `taskfiles/zig.yml`: asdf 6,8–10,39–40
- `zinitrc`: WSL 69; asdf 54
- `zshenv`: tmux 44
