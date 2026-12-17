| ID | Source:lines | Proposal | Status | Evidence at 7fa905d (paths and search keys below) |
|---|---|---|---|---|
| D01 | README.md:162–171,236 | Keep publishing automatic tags and changelogs via Release Please. | Superseded | `git log -1 --format=%s aed2134` → `chore(ci): remove unnecessary release workflow`. `git ls-files .github/workflows` → only `ci.yml`. Conventional commits remain (lefthook.yml:18–23). |
| D02 | docs/README.md:7–18,80–84,88,90–91 | Write dated session notes with context, tests and follow-ups; review before commit. | Superseded | agents/dev-root/AGENTS.md:25,29,33,39 puts ongoing work in docket and build reports. See builds/dot-7zo.11/report.md:19–25,52–66 for an example. |
| D03 | docs/README.md:21–76,89 | Maintain the chronological session index. | Open | Nine links there; `git ls-files docs/sessions` piped to `wc -l` → 34. |
| D04 | docs/post_install.md:5–23,28 | Run the Powerlevel10k wizard and tune its two-line prompt. | Superseded | zshrc:108–114 starts Starship; README.md:35 agrees. taskfiles/dotfiles.yml:138–142 still prints the obsolete instructions. |
| D05 | docs/post_install.md:25–29 | Tell the user to restart or reload the shell after install. | Done | taskfiles/dotfiles.yml:138–142 prints the guide containing line 27. This is a user step, not an automatic restart. |
| T01 | R34–40, N112 | Set WezTerm Ctrl-Space, leave Ctrl-D to the application, add splits, navigation, zoom and tab shortcuts. | Done | W256–301,349–375,410–476. No explicit Ctrl-D override in that key list. |
| T02 | R42–46,99; P413 | Fix Windows clipping with OpenGL and document the backend. | Done | W24–31,205–206 explains the Windows choice; other platforms use WebGpu. |
| T03 | R44–46,100 | Set and recommend 10 pt FiraCode with line height 1.05. | Superseded | W25–34 uses FiraCode at 11 pt and 1.0. |
| T04 | R48–53 | Use opaque, higher-contrast Tokyo Night colors. | Done | W21,93–124,185–186 sets the palette and opacity. |
| T05 | R55–57 | Discover WSL distributions and launch the default. | Done | W216–232 calls `default_wsl_domains()` and launches `wsl.exe`. Legacy only. |
| T06 | R68–72,968,1137 | Verify CMD shortcuts on Mac. | Open | W251–252 selects CMD; R69 says untested. |
| T07 | R73,968 | Check Mac blur at 20. | Open | W185–190 also sets full opacity. Verify the visible result rather than just the value. |
| T08 | R74,968 | Check native Mac fullscreen behavior. | Open | W537 sets it false; no Mac result here. |
| T09 | R75,968 | Check FiraCode rendering on Mac. | Open | W24–34 sets the font; W205–206 selects a different backend from Windows. |
| T10 | R77–85,972 | Derive the darkened colors from the active scheme. | Open | W21,83–100,124–177 still contain literal colors. |
| T11 | R88–92 | Try an 11 pt tab font and check for clipping. | Open | W69–79 sets 11 pt Regular but disables the fancy tab bar. No visual result for the experiment. |
| T12 | R94–98,970 | Backfill final status in the WSL session note. | Superseded | The WSL handoff N108–117 assumes a retired primary platform. See scope S below. |
| T13 | R101 | Add a key reference. | Done | KEYBINDINGS.md:7–24,64–120 and README.md:65–86. See T20 for a mismatch. |
| T14 | R673–684, N114 | Change tmux leader to Ctrl-S. | Done | M62–65 sets Ctrl-S primary and retains Ctrl-Z secondary. |
| T15 | R685 | Disable Ctrl-Z in Neovim terminals. | Done | K127 maps it to no-op. |
| T16 | R686 | Disable tty flow control for Ctrl-S. | Done | config/zsh/settings.zsh:1–5 guards `stty -ixon` with a TTY check. |
| T17 | R687 | Send intentional suspend with WezTerm leader-z. | Done | W511–516 sends Ctrl-Z. |
| T18 | R953,984,1082–84,1133 | Switch tmux to Shift-Space. | Superseded | R683–687 and M62–65 chose Ctrl-S instead. |
| T19 | R753–787, N113; README.md:65–86 | Align pane navigation, resize, zoom, equalize where supported, rotate and last pane. | Done | K131–164, M49–52,132–149, W283–301,327–395. The guide already marks WezTerm equalize unavailable. |
| T20 | R767,774–779; README.md:65–86 | Make uppercase HJKL move or swap panes across hosts. | Superseded | M126–129 swaps directionally; W304–323 opens the same pane picker for every direction. Document the difference. |
| T21 | R784–785 | Retire the external tmux resizer and redundant directional resize bindings. | Done | M132–135 uses built-in resize, M152–153 assigns arrows to zoom; plugin list M233–273 omits the resizer. |
| T22 | R797 | Use smart column selection only horizontally. | Done | scripts/tmux-smart-select-pane.sh:19–46,48–55 handles left/right and falls back to normal selection. |
| T23 | R464–480,487–488,959,1059,1121 | Install resurrect and continuum; save every 15 minutes and restore automatically. | Open | Neither appears in M233–273. Herdr is primary (AGENTS.md:41–49), not a tmux restore implementation. |
| T24 | R481–485 | Restore Neovim sessions and pane contents with tmux. | Open | M233–273 lacks the restore plugins; no resurrect strategy there. |
| T25 | R491–494 | Add manual save/restore aliases `tss`, `tsr`. | Open | Search A returned no matches. Depends on T23. |
| T26 | R1139 | Restart tmux to verify persistence. | Open | T23 prerequisites missing at M233–273. |
| T27 | R803–816,969 | Document sessionist, copycat, thumbs, extrakto and ff keys. | Open | M239–259 loads them. KEYBINDINGS.md:64–120 covers general keys; `git grep -iE 'sessionist\|copycat\|thumbs\|extrakto\|tmux-ff' -- KEYBINDINGS.md` → no matches. R814's resizer was retired (T21). |
| E01 | R107–141,932,1056,1078–80,1114 | Add LuaSnip with friendly-snippets. | Open | Search E finds no LuaSnip. config/nvim/lazy-lock.json:16 already pins friendly-snippets. B125 already enables a snippets source. This does not prove snippets are broken. |
| E02 | R130–140,194–199 | Support forward/backward placeholder jumps. | Done | B14–30 uses blink's `snippet_forward` and `snippet_backward`, not the proposed LuaSnip mappings. |
| E03 | R144–166,933,1080 | Add Elixir `lvc`, `gs`, `schema`, `test`, `defm`, `pipe` templates. | Open | Search F: no custom snippet tree. Projectionist's generic module/test templates at J46–59 are different. |
| E04 | R152,168–173 | Add Ruby RSpec `desc`, `cont`, `let`, `before` and FactoryBot `create`. | Open | F: no custom snippet tree. |
| E05 | R153,175–180,934,1080 | Add TS/React `rfc`, `us`, `ue`, `interface`, `type`. | Open | F: no custom snippet tree. |
| E06 | R154,182–186 | Add Lua autocmd, keymap, command and plugin templates. | Open | F: no custom snippet tree. J11–22 provides file templates, not these triggers. |
| E07 | R155 | Add a JavaScript library (no triggers specified). | Open | F: no custom snippet tree. |
| E08 | R188–199,935,1134 | Test expansion and Tab/Shift-Tab conflicts. | Open | B14–30 chains completion and snippet actions; the example `lvc` is missing (F). |
| E09 | R188–199,818–829,964 | Write a workflow cheat sheet, language list, authoring guide and Copilot comparison. | Open | F: no `docs/snippet-guide.md`; docs/README.md:21–76 indexes sessions only. |
| E10 | R1142 | Expand the library over time. | Open | F: no initial library yet. |
| E11 | R279–304,330–332,938,1057,1086–88,1113 | Configure Dadbod browser, queries and database commands. | Done | DB5–22 uses leader-Du/Df/Da, not db/dq. `git log -1 --format=%s 9ea06ce` → `feat(nvim): add vim-dadbod database UI plugin`. |
| E12 | R312–325,333 | Complete SQL in SQL/MySQL/PLSQL buffers. | Done | DB31–44 sets an omnifunc. It does not register the sample cmp source or promise automatic blink suggestions. |
| E13 | R305–309,939,1144 | Supply per-project DB connections. | Superseded | DB15,24–28 provides an add command and deliberately leaves examples commented for project-local setup. AGENTS.md:12–18 excludes private settings. |
| E14 | R940 | Smoke-test the database UI. | Open | DB11–28 supplies commands but no test database or result. |
| E15 | R335–349,943,1057,1090–92,1116–17 | Install vim-test and consume its key table. | Open | K229–234 defines the table; `git grep -n vim_test_mappings -- config/nvim` → only that definition. E finds no plugin. |
| E16 | R350–355,944 | Configure Vimux, ExUnit trace and RSpec documentation runners. | Open | `git grep -niE 'vimux\|test#(strategy\|elixir\|ruby)' -- config/nvim` → no matches. |
| E17 | R359–363,945 | Test nearest, file, suite and last bindings. | Open | KEYBINDINGS.md:288–296 advertises K229–234 despite E15. |
| E18 | R365–376,962,985 | Bind Copilot Chat, explain and review. | Open | E finds no CopilotChat. config/nvim/lazy-lock.json:12 pins copilot.lua, a different plugin. |
| E19 | R379–389,963,986 | Map Twilight toggle to leader-tz. | Open | config/nvim/lua/plugins/twilight.lua:4–6 exposes commands only. |
| E20 | R395–429,948,1058,1120 | Add nvim-dap, UI, auto-open, breakpoint, continue and step keys. | Open | E finds no nvim-dap. R416 and R299 both propose leader-db, but DB13 uses Du. |
| E21 | R430–453,949 | Configure ElixirLS debug launches for Mix tests and Phoenix. | Open | config/nvim/lua/plugins/lspconfig.lua:82–85 is language support. `git grep -nE 'mix_task\|elixir-ls-debugger' -- config/nvim` → no matches. |
| E22 | R458–462,950,1138 | Test breakpoints, stepping, variables and stack in a real project. | Open | R1138 requires an active Elixir project; E20–21 absent. |
| E23 | R731–735,974,988,1126 | Add next/previous Gitsigns hunk navigation. | Open | config/nvim/lazy-lock.json:17 pins Gitsigns; E finds no explicit commands. Check inherited defaults first. |
| E24 | R736–738 | Bind hunk preview, stage and reset. | Open | Same pin at config/nvim/lazy-lock.json:17; E finds no explicit actions. |
| E25 | R742–746 | Wire Portal backward/forward. | Done | config/nvim/lua/plugins/portal.lua:5–6 consumes K382–384. |
| E26 | R747,973,987,1125 | Add interactive Portal jumplist. | Open | K382–384 has directional jumps only. |
| E27 | R748 | Add Portal changelist. | Open | K206 already assigns leader-pc to `Lazy clean`; K382–384 lacks this action. |
| E28 | R749 | Add Portal quickfix. | Open | K382–384 lacks quickfix. |
| E29 | R831–837,971 | Document Projectionist `:E*` commands. | Open | J1,11–128 gives a generic comment and type declarations, not a command list. |
| E30 | R838,971,1124 | Add Phoenix LiveView templates. | Open | J46–59 defines generic tests and modules only. |
| E31 | R839,971,1124 | Add Ecto context templates. | Open | J46–59 has no context template. |
| E32 | R1143 | Tailor projections per project. | Open | J133–139 merges existing heuristics; project-specific work cannot be inferred from that merge. |
| Z01 | R204–222,264–265 | Search prompts by filename and YAML tags with fzf. | Open | Search Z: no prompt selector/library; config/zsh/functions.zsh:16–25 selects ordinary files. |
| Z02 | R221,266,268 | Add syntax-highlighted preview and fzf-tmux popup. | Open | aliases:158 has generic bat preview and config/zsh/functions.zsh:18 has a popup, not a prompt browser. |
| Z03 | R222,267 | Support copying a selected prompt across platforms. | Open | Z finds no prompt function. M299–310 shows current clipboard tools; the Windows half is obsolete (S). |
| Z04 | R222,269 | Create/edit prompts via flags and Ctrl-N/E. | Open | config/zsh/functions.zsh:16–25 opens selected files, not prompt creation. |
| Z05 | R224–230 | Bind Ctrl-O to insert the selection at the ZLE cursor. | Open | config/zsh/keybindings.zsh:52–59 binds history and file widgets; Z finds no prompt widget. |
| Z06 | R232–261 | Seed tagged refactor, review, generate and debug folders. | Open | `git ls-files '*prompt*'` → no output. No personal prompt folders inspected. |
| Z07 | R501–572,955 | Generate a Phoenix Taskfile via `init-task` (dev, tests/watch, DB, lint, format, CI, dependencies). | Open | F: no generator; A: no alias. Taskfile.dist.yml:104–113 drives dotfiles itself. |
| Z08 | R575–615,961 | Generate a PR draft from commits and diff stats with test, screenshot and issue placeholders. | Superseded | agents/dev-root/AGENTS.md:32 mandates the `pr` skill. config/zsh/functions.zsh:1–10 edits an existing body. R601–603 are template text, not three repo tests. |
| Z09 | R617–631,960 | Add branch selection with a commit preview. | Open | config/zsh/functions.zsh:42–60 already has `fgco`, but no preview. |
| Z10 | R633–640,960 | Preview a process command before selecting it in fkill. | Open | config/zsh/functions.zsh:32–39 selects without a preview. |
| Z11 | R642–645,960 | Open files from a bat preview picker. | Open | config/zsh/functions.zsh:16–25 opens files without preview. R644 searches files, not recency. |
| Z12 | R647–653,960 | Switch tmux windows with pane previews. | Open | M192 selects sessions, not windows; Z finds no `tw`. |
| Z13 | R655–666,960 | Create/attach project tmux sessions with `tp`. | Open | A and Z: no alias/function. aliases:231–251 handles airmux and Herdr separately. |
| Z14 | R691–699,954,982 | Alias cat to bat. | Open | A: absent. aliases:217 covers the Ubuntu binary name, not cat. |
| Z15 | R700,954 | Alias diff to delta. | Open | A: absent. |
| Z16 | R701,954 | Alias top to btop. | Open | aliases:23 currently selects sudo htop. |
| Z17 | R704,954 | Add `gundo` for undoing the last commit while keeping changes staged. | Open | A: absent. agents/dev-root/AGENTS.md:51–52 cautions about destructive Git commands. |
| Z18 | R705,954 | Add `gclean` to delete merged branches. | Open | A: absent. R705's example filters only the current branch. |
| Z19 | R708,954,983 | `tn`: new named tmux session. | Open | A: absent. |
| Z20 | R709,954,983 | `ta`: attach to a named session. | Open | A: absent. |
| Z21 | R710,954,983 | `tls`: list sessions. | Open | A: absent. |
| Z22 | R711,954,983 | `tks`: kill a named session. | Open | A: absent. |
| Z23 | R714,954 | `iexc`: Phoenix server in IEx. | Open | aliases:269–275 separates IEx and server; A: absent. |
| Z24 | R715,954 | `mtc`: Mix test coverage. | Open | aliases:276 is plain test; A: absent. |
| Z25 | R716,954 | `mxd`: Mix xref stats. | Open | A: absent from the tracked aliases and shell modules. |
| Z26 | R719,954 | Edit `.envrc` and automatically approve it. | Open | A: absent. R719 couples editor success to permission to run the file. |
| Z27 | R722,954 | Jump to a project with fzf/zoxide. | Open | aliases:159 has generic `fcd`, not the scoped project roots. R722's sample does not call zoxide. |
| I01 | R845–853; docs/README.md:35,50–53 | Remove the parallel Ruby installer and separate bootstrap from Task. | Done | installer/README.md:169–171 and setup.sh:5–36 describe and implement the split. |
| I02 | R855–861 | Delete the Debian setup file. | Done | F: not tracked. |
| I03 | R862 | Drop the Debian dispatch branch. | Done | setup.sh:15–34 and installer/lib/detect-os.sh:20–23,38–49 have no standalone Debian route. |
| I04 | R863 | Remove Debian support claims from the README. | Done | `git grep -in Debian -- README.md` → no matches. installer/README.md:90 still makes the claim separately. |
| I05 | R865–882,886 | Separate platform scripts and shared installer library. | Done | setup.sh:5–34 uses installer/lib and installer/platforms. |
| I06 | R873–881,887 | Rename the entry point and split out gitconfig and title files. | Superseded | setup.sh:5–36 remains the entry point. `git ls-files installer` → README.md, lib/{detect-os,shared}.sh and platforms/{darwin,omarchy,ubuntu}.sh. Banner lives in scripts/banner.sh:3–24. |
| I07 | R888 | Update internal script references after moves. | Done | setup.sh:5,12,15–34 points at the files listed in I06. |
| I08 | R889,921 | Test Ubuntu and keep only Ubuntu plus Mac. | Superseded | S replaces Ubuntu with Omarchy. setup.sh:15–34 still has a legacy route. |
| I09 | R889 | Test the reorganized installer on macOS. | Open | installer/README.md:65–73,112–133 documents the path and checks, not a fresh Mac result. |
| I10 | R891–896 | Personalize the ASCII title. | Done | scripts/banner.sh:3–24. `git log -1 --format=%s 722228d` → `feat(scripts): update banner to cyberpunk ASCII art`. |
| I11 | R898–906,919–923 | Reduce bootstrap to detection, shared/platform setup and Task handoff. | Done | setup.sh:5–36 does that. It is 36 physical lines, not the suggested ~20. |
| I12 | R908–913 | Write installer architecture guide. | Done | installer/README.md:9–84,169. See I04 for stale scope. |
| I13 | R914; README.md:181–230 | Explain install vs sync accurately. | Open | README.md:222 says sync skips packages; taskfiles/dotfiles.yml:153–161 schedules package tasks. |
| I14 | R915 | Comment complex Task logic. | Done | taskfiles/dotfiles.yml:225–231,277–282,308–311 and Taskfile.dist.yml:271–286 explain non-obvious branches. |
| I15 | R916 | Add a prerequisite doctor. | Done | Taskfile.dist.yml:156–167,271–286. |
| I16 | R917 | Show planned actions in the install banner. | Open | Taskfile.dist.yml:104–108,342–348 runs scripts/banner.sh:3–24,39–90, which animates a title, not an action list. |
| G01 | G4,26–34,62 | Add Ghostty alongside WezTerm and link its config, originally Mac first. | Done | installer/platforms/omarchy.sh:37 picks Ghostty; taskfiles/dotfiles.yml:243–286 handles links; Brewfile:7 retains WezTerm. Omarchy shipped first. |
| G02 | G34,64 | Choose TokyoNight, FiraCode with fallbacks and 11 vs 17 pt. | Done | GH5–13 chooses 11, FiraCode and JetBrainsMono. Omarchy's live theme wins. |
| G03 | G34 | Set padding and ligatures, optionally opacity/blur and Cascadia fallback. | Open | GH4–16 has no such overrides. config/ghostty/config:7–15 also loads external settings. |
| G04 | G35 | Use Mac tab titlebar style. | Done | GH14 specifies tabs. |
| G05 | G36 | Verify injected shell integration, cursor and command-finish notifications. | Open | config/ghostty/config:7–15 delegates to includes; GH1–57 has no explicit integration check. |
| G06 | G37 | Bind Ctrl-Shift-C/V and Shift-Insert. | Done | GH16–19. |
| G07 | G37 | Match Mac Command copy/paste behavior. | Open | GH16–19 only specifies Ctrl and Shift combinations. Defaults untested. |
| G08 | G38–39,63 | Use native leader-hjkl split navigation instead of forwarding to tmux. | Done | GH21–26. |
| G09 | G40 | Bind Ctrl-hjkl resize after the leader. | Done | GH28–32. |
| G10 | G41 | Split down/right with s/v. | Done | GH34–36. |
| G11 | G42 | Zoom and equalize. | Done | GH37–38. |
| G12 | G43 | New and last tab. | Done | GH41–45 adds next/previous too. |
| G13 | G43 | Use direct CMD/Ctrl-digit for tabs. | Superseded | GH46–54 uses leader then 1–9 instead. |
| G14 | G44,63 | Map leader-[ to a scrollback equivalent or document the copy-mode gap. | Open | GH21–57 lacks it. `git grep -i ghostty -- KEYBINDINGS.md` → no matches. |
| G15 | G45 | Add a global Mac quick-terminal shortcut. | Open | `git grep -n toggle_quick_terminal -- config/ghostty` → no matches. |
| G16 | G46,49 | Keep optional machine overrides untracked. | Done | config/ghostty/config:14–15 and .gitignore:39. No tracked example. |
| G17 | G47 | Omit the custom shader. | Done | GH1–57 contains no shader dependency. |
| G18 | G51–54 | Add a Ghostty Homebrew cask only after validation. | Open | `git grep -i ghostty -- Brewfile` → no matches. Brewfile:7 selects WezTerm. |
| G19 | G14–22,53,62 | Choose WSLg or a native fork; add apt/manual setup and launch instructions. | Superseded | S. installer/platforms/omarchy.sh:37 supplies the Linux host. |
| G20 | G57 | Add Ghostty and caveats to the key chart. | Open | KEYBINDINGS.md:7–24 covers older hosts; G14 search is empty. |
| G21 | G57 | Add Ghostty to README pane management. | Open | README.md:65–86 lacks Ghostty; :111–117 discusses install and fonts only. |
| G22 | G58 | Add the config to the agent guide. | Done | AGENTS.md:29–34 covers links and include precedence. CLAUDE.md links to it (AGENTS.md:3–5). |
| G23 | G59 | Add an implementation session note. | Superseded | D02. `git ls-files '*ghostty*'` → config/ghostty/config, config/ghostty/house.conf and the plan. |
| G24 | G66–67 | Verify Mac installation, links, rendering, keys, clipboard and shell. | Open | G18 lacks cask wiring; GH14 is configuration only. |
| G25 | G68 | Compare WSLg/fork latency and scrolling with Windows WezTerm. | Superseded | S; G68 was conditional on G19. |
| C01 | C8–10 | Detect Mac versus Linux tmux shell. | Done | M14–16 selects the zsh path. |
| C02 | C27–31,89 | Reload tmux and confirm the message. | Superseded | S retires the WSL test. M68 still binds reload and prints the message. |
| C03 | R996–1004; C12–17,33–43,90; P17–26; N111,128–138 | Copy with y to the Windows clipboard. | Done | M299–300 binds it. R1004 records the historical test. |
| C04 | R1004; C45–51,91 | Copy with Enter. | Done | M301 binds Enter. R1004 records the historical test. |
| C05 | R1004; C53–57,92,112–114 | Auto-copy mouse selections. | Superseded | M302–303 explicitly unbinds drag-end. `git log -1 --format=%s 2bbaa70` → `fix(tmux): disable mouse-drag clipboard to prevent accidental overwrites`. |
| C06 | C42–43,50–51,93 | Paste the selection into a Windows app. | Done | R1004 reports outbound copy worked. M300–301 retains the keyboard path only. |
| C07 | R1005; C59–69,94,107–110; N139–144 | Paste from Windows via the emulator rather than tmux's buffer. | Done | W270–280 implements clipboard paste; R1005 reports Ctrl-Shift-V. No right-click test inferred. |
| C08 | C71–84 | Verify visual, block, navigation, alternate copy and search keys on WSL. | Superseded | S. M299–310 now distinguishes Windows, pbcopy and Wayland; R1004 does not attest the full matrix. |
| C09 | R1006,1014–15; P26,414 | Optimize bracketed paste and set WezTerm `paste_speed = 0`. | Superseded | config/zsh/settings.zsh:7–10 retains the shell optimization. `git grep -n paste_speed -- config/wezterm` → no matches; no current zero-delay claim. |
| C10 | R1007; C139 | Publish copy instructions and close the roadmap item. | Done | C33–84 contains the guide and R996–1007 marks it complete. |
| C11 | C140 | Record clipboard issues found. | Done | C96–114 documents troubleshooting; commit 2bbaa70 records why mouse behavior changed. |
| C12 | C141; P558 | Try win32yank. | Superseded | S. M304–310 uses pbcopy or wl-copy on current targets. |
| P01 | R1020–42; N17–32; P80–95,445,582–584 | Create the WSL benchmark script. | Superseded | S; F finds no script or baseline file. |
| P02 | P38–44,87,425; N29–36 | Measure zsh startup against 300 ms. | Superseded | S; P425 still says TBD. |
| P03 | P46–53,88,426; N37 | Measure large-repo status against 100 ms. | Superseded | S; P426 says TBD. |
| P04 | P55–62,89,427; N38 | Benchmark fd file search. | Superseded | S; P427 says TBD. |
| P05 | P59,89,428; N39 | Benchmark rg content search. | Superseded | S; P428 says TBD. |
| P06 | P64–68,430 | Measure tmux window, pane and copy latency. | Superseded | S; P430 is subjective. |
| P07 | P70–74,429 | Check terminal input, command delay and completion speed. | Superseded | S; P429 is subjective. |
| P08 | P90,447,602; N32,41–43 | Save baseline, document findings and review the next phase. | Superseded | S; F lacks the requested output; P602 conditions review on it. |
| P09 | P91; N35–39 | Rank bottlenecks against the targets. | Superseded | S; P425–428 never fills the measurements. |
| P10 | P137,158–160,446 | Research VM memory allocation. | Superseded | S; P133–134 describes WSL defaults. |
| P11 | P138,162–164 | Choose a processor count. | Superseded | S; P149–155 targets a Windows VM file. |
| P12 | P139,166–171 | Size and locate swap. | Superseded | S; P149–155. |
| P13 | P140,176–183 | Research networking, DNS and firewall settings. | Superseded | S; P149–155. |
| P14 | P141,173–174 | Research VM I/O and page reporting. | Superseded | S; P149–155. |
| P15 | P149–197,586; N51; R1028 | Create a documented default `.wslconfig`, including virtualization and idle settings. | Superseded | S; P133–134 says none existed; P149–194 is a sample. |
| P16 | P198,450 | Try conservative VM settings. | Superseded | S; P196–201 is an unchecked test plan. |
| P17 | P199,452 | Measure the VM changes. | Superseded | S; P425–428 lacks results. |
| P18 | P200 | Iterate based on measured gains. | Superseded | S; P425–428 lacks results. |
| P19 | P201,452 | Publish the final VM settings. | Superseded | S; P149–194 is still labeled a template. |
| P20 | P211,216,255–264 | Audit project placement off Windows mounts. | Superseded | S; agents/dev-root/AGENTS.md:45–49 already gives the historical placement rule. |
| P21 | P217,221–253,451,590; N51 | Tune mount metadata and related `/etc/wsl.conf` settings. | Superseded | S; P226–228 names WSL explicitly. |
| P22 | P218 | Test filesystem cache settings. | Superseded | S; P212–213 marks these unknown. |
| P23 | P219,452 | Benchmark filesystem changes. | Superseded | S; P427–428 still TBD. |
| P24 | P316,322–325,455; R1029; N52 | Establish Git baselines in small and large repositories. | Superseded | S; P426 lacks the large-repo result. |
| P25 | P276–313,317,594 | Stage Git tuning one option at a time: monitor, untracked cache, preload, manyFiles, index v4, pack/fetch/checkout parallelism. | Superseded | S; P273–274 records unknowns, not measured defaults for the supported hosts. |
| P26 | P318 | Benchmark each Git change. | Superseded | S; P426 is TBD. |
| P27 | P319,457 | Record Git gains. | Superseded | S; P432–438 is an empty reporting recipe. |
| P28 | P320 | Promote only proven changes to gitconfig. | Superseded | S; P426 has no successful measurements to promote. |
| P29 | P338–346,356–361,456; N52 | Profile zinit, asdf, fzf, zoxide and completions separately. | Superseded | S; AGENTS.md:29–31 distinguishes Omarchy mise from the asdf premise. |
| P30 | P350 | Lazy-load heavy plugins. | Superseded | S for the WSL project; zinitrc:72 already uses `wait` selectively. |
| P31 | P351 | Remove repeated compinit calls. | Superseded | zinitrc:46–59 explains the early pass; config/zsh/completions.zsh:26–36 handles refresh separately. Don't delete based on call count. |
| P32 | P352 | Order completion initialization before dependent plugins. | Done | zinitrc:46–62 explicitly runs compinit before fzf-tab. |
| P33 | P353 | Cache completion dumps. | Done | config/zsh/completions.zsh:26–36 uses a 24-hour refresh and `compinit -C`. |
| P34 | P354 | Defer other nonessential initialization. | Superseded | S; zinitrc:72 is selective, not proof of the WSL target. |
| P35 | P371,376–386,460; N53; R1030 | Inspect WSL kernel version and parameters. | Superseded | S; P393 makes advanced work conditional on unmet targets. |
| P36 | P372,389 | Research custom kernel parameters. | Superseded | S; P185–186 proposes the VM command line. |
| P37 | P373,390 | Test I/O schedulers. | Superseded | S; P393 conditions this on earlier results. |
| P38 | P374,559 | Investigate compile flags and build a custom WSL kernel. | Superseded | S; P559 explicitly targets WSL. |
| P39 | P391 | Tune advanced VM settings. | Superseded | S; P393 is conditional. |
| P40 | P403,461 | Audit tmux plugins for lag. | Superseded | S; M233–273 lists plugins, not a performance finding. |
| P41 | P404 | Check tmux status refresh. | Superseded | S; M101 sets five seconds. |
| P42 | P405 | Tune history if needed. | Superseded | S; M185 sets 100000 lines, no measured problem at P430. |
| P43 | P408 | Check large-file LSP performance. | Superseded | S; P397–410 is a WSL checklist without results. |
| P44 | P409 | Verify Treesitter performance. | Superseded | S; P397–410. |
| P45 | P410 | Profile plugin loading. | Superseded | S; P397–410. |
| P46 | P415 | Review remaining WezTerm performance settings. | Superseded | S; W205–206 makes the Windows backend different. |
| P47 | P432–438,452,457,462; N49–53 | Track before/after, subjective impact and issues; publish final results and update roadmap. | Superseded | S; P423–430 still shows only targets and impressions. |
| P48 | P523–526 | Consider the Windows scanning workaround. | Superseded | S; P523–526 concerns only Windows virtual disks. |
| P49 | P528–530 | Adjust VM idle time to release memory. | Superseded | S; P191–193 is a WSL-only setting. |
| P50 | P532–534 | Address corporate-network DNS latency. | Superseded | S; P532–534 describes WSL resolver overrides only. |
| P51 | P560 | Try a RAM disk for temporary storage. | Superseded | S; P555–561 is speculative WSL work. |
| P52 | P561 | Try profile-guided builds of hot tools. | Superseded | S; P555–561 names no measured bottleneck. |
| P53 | P564 | Repeat the WSL baseline monthly. | Superseded | S; P425–428 lacks an initial baseline. |
| P54 | P565 | Retune `.wslconfig` after RAM upgrades. | Superseded | S; P133–134 describes WSL defaults. |
| P55 | P566 | Review new WSL features after Windows updates. | Superseded | S; P3 defines the retired target. |
| P56 | P567 | Keep the WSL kernel current. | Superseded | S; P365–378 identifies the kernel. |
| P57 | N89–122,148–157 | Resume the Windows-first plan in future agent sessions. | Superseded | S; AGENTS.md:22–49 describes the Omarchy/Herdr setup. |
| B01 | X15 | Provision lefthook and gitleaks. | Done | .tool-versions:3–4 pins both; taskfiles/dotfiles.yml:119–122 invokes the tool managers. |
| B02 | X15 | Provision cog for commit validation. | Open | Brewfile:236 lists cocogitto; .tool-versions:1–10 lacks it. lefthook.yml:21 requires it. No clean Omarchy provision proved. |
| B03 | X16 | Initialize a local Beads store and export issues on commit. | Superseded | AGENTS.md:99–101,110–116 and lefthook.yml:15–16 use docket, not Beads. |
| B04 | X17 | Make lefthook the sole runner for staged scans, formatting and commit messages. | Done | lefthook.yml:6–23; builds/dot-7zo.11/report.md:66 records hook execution at an earlier tracker stage. |
| B05 | X17 | Run CI on pre-push. | Superseded | lefthook.yml:18–23 runs it at commit-msg instead. |
| B06 | X17; README.md:237 | Install hooks in both install and sync. | Done | taskfiles/dotfiles.yml:122,158,304–311. |
| B07 | X17 | Have doctor reject missing or displaced lefthook. | Done | Taskfile.dist.yml:271–286. |
| B08 | X18 | Extend gitleaks with private-file path detection and exceptions. | Done | .gitleaks.toml:5–25 extends defaults and defines the rule and allowlist. |
| B09 | X18 | Prove a staged path is blocked. | Open | .gitleaks.toml:11–25 and lefthook.yml:10 establish wiring only. The historical report exists (B19); no planted commit attempted. |
| B10 | X19 | Move machine-specific Git settings out of tracked config. | Done | Commit 8a5d9bc records the move. gitconfig:136 includes local settings. Beads role obsolete per B03. |
| B11 | X19 | Remove duplicate local-bin PATH entry. | Done | zshrc:45 retains one HOME-relative addition; commit 8a5d9bc records removal. |
| B12 | X19 | Move the machine-specific tunnel alias out; retain local sourcing. | Done | Commit 8a5d9bc and aliases:304. No private file checked. |
| B13 | X19 | Make the gh helper path-independent. | Done | gitconfig:139,142 invokes gh by name. |
| B14 | X20 | Consolidate agent instructions, checks, links and local overrides; symlink CLAUDE.md. | Done | AGENTS.md:1–19,51–58,77–83,103–116; `git ls-files -s CLAUDE.md` → mode 120000. Longer than the old size estimate. |
| B15 | X20 | Keep Codex hooks and Beads skill only if usable. | Open | .codex/hooks.json:7,19,31,43 still requests the retired tool despite AGENTS.md:99–101. |
| B16 | X21 | Scan history in CI with the same rules. | Done | .github/workflows/ci.yml:25–32. |
| B17 | X22 | Ignore Go telemetry and review other generated config state. | Done | .gitignore:27 excludes telemetry; config/herdr-app/.gitignore:1–8 is another state exclusion. No live-state audit repeated. |
| B18 | X23 | Preserve verbose commit alias `gct`. | Done | aliases:306. |
| B19 | X30–31 | File the retro report. | Done | `git ls-files docs/sessions/dotfiles-retro.md` → that path; commit a47a31d. Contents excluded from this inventory. |
| B20 | X31; V68,94 | Print a completion marker and scrape scrollback. | Superseded | H93–94 and builds/dot-7zo.13/brief.md:11 use a report file and `hc send`. |
| H01 | H24–27,97–99 | Retain offline foreman tickets until docket ships. | Superseded | AGENTS.md:110–116 now requires docket here. |
| H02 | H28,46–47; V140–143 | Make app/core primary, leave old multiplexer unused and tmux separate. | Done | config/herdr-app/AGENTS.local.md:3–4, AGENTS.md:41–49. |
| H03 | H48–50,214 | Allow-list app settings, notes, programs and personal extensions. | Done | config/herdr-app/.gitignore:1–8 and AGENTS.local.md:6–8 require review by name. builds/dot-7zo.13/report.md:14 records no programs file. |
| H04 | H49–50,214 | Allow-list core config and templates, not runtime state. | Done | config/herdr-core/.gitignore:1–6. `git ls-files config/herdr-core` → only .gitignore. No invented config. |
| H05 | H28,51–52; V142–143 | Leave keys untracked until customized. | Superseded | config/herdr-app/AGENTS.local.md:6 and keys.json:54–62 show custom Ctrl-S and leader/copy mods. |
| H06 | H53–54 | Preserve the old multiplexer config. | Done | builds/dot-7zo.13/report.md:13 identifies the tracked config/herdr/config.toml. |
| H07 | H55–59 | Link all three directories on Omarchy while preserving existing state. | Done | taskfiles/dotfiles.yml:245–249,277–286 guards the live app and copies state without overwriting tracked files. Scratch proof: builds/dot-7zo.13/report.md:1,15. |
| H08 | H60,158–161,190,198–200 | Verify live links, restart persistence and settings-only diff. | Open | builds/dot-7zo.13/report.md:1,15,19–29 explicitly leaves cutover to the owner. Not evidence that it is still pending today. |
| H09 | H61–63,210,214 | Write customization rules and clone shipped assets before editing. | Done | config/herdr-app/AGENTS.local.md:3–8. |
| H10 | H64–66,164–166 | Install app/core on fresh Omarchy only and leave existing installs alone. | Done | taskfiles/pacman.yml:22,43–46; builds/dot-7zo.14/report.md:10–17,23,39 reports live skip and simulated absent branch. |
| H11 | H67 | Disable telemetry and follow Omarchy theme. | Done | config/herdr-app/settings.json:11–13. |
| H12 | H71–73,156–157,209 | Route three Elixir editor variables to a new Herdr pane or plain Neovim. | Done | config/zsh/editor.zsh:5–13; builds/dot-7zo.11/report.md:19–22 records line navigation. |
| H13 | H71–73,156–157 | Always use a tmux popup for all three variables. | Superseded | builds/dot-7zo.11/report.md:25,78 records accepted nvr overrides; config/zsh/nvr.zsh:52,61. |
| H14 | H74–75,162–163 | Remove fta, ftk, tat, sesh and muxconfig; check shell and CI. | Done | builds/dot-7zo.11/report.md:38–40,52–66; commit ed5ffcc. |
| H15 | H76,162–163 | Remove the foreman-backed coordinator function and layout; expect `coord` missing. | Superseded | builds/dot-7zo.11/report.md:57 checks layout removal. aliases:233–251 now calls `coordinator-start --focus`; the old absence test is stale. |
| H16 | H77 | Preserve separate tmux and its plugins. | Done | M233–273 and config/herdr-app/AGENTS.local.md:3. |
| H17 | H81–85 | Move dispatch to hc, retaining briefs, model policy and close-out checks. | Done | agents/dev-root/AGENTS.md:39 and builds/dot-dev/report.md:31–33,39,47,65 describe the adopted dispatch workflow. Exact external policies unverified. |
| H18 | H86–88,211; V95–100 | Launch interactive pi child per worktree with ticket and space labels. | Done | builds/dot-dev/report.md:65 records `--bg`, isolated cwd and both labels; agents/dev-root/AGENTS.md:39. |
| H19 | H89–92 | Survive coordinator exit and recover by label, reports and new address. | Done | builds/dot-dev/report.md:53,65 records outlive-parent and recovery; builds/dot-7zo.13/brief.md:12 requires address changes. No crash test inferred. |
| H20 | H93–94,149; V108–112 | Send brief first, require report message plus file. | Done | builds/dot-dev/report.md:32,65; builds/dot-7zo.13/brief.md:11 and corresponding report.md:1–3. |
| H21 | H95–99; V101–107 | Route build questions and answers through the coordinator. | Done | builds/dot-7zo.13/brief.md:10 and agents/dev-root/AGENTS.md:39. |
| H22 | H25,97–99; V104–105 | Replace chat-only/interim owner questions with durable records. | Done | AGENTS.md:60–75 uses docket questions and a reminder hook; agents/dev-root/AGENTS.md:25 assigns ownership. |
| H23 | H100–102,146; V113 | Give the coordinator publication responsibility, protect main and require merge approval. | Done | agents/dev-root/AGENTS.md:32 supersedes merely showing push commands. builds/dot-7zo.13/brief.md:6 bars build publication. |
| H24 | H103–106,210; V96 | Put shared rules into each brief rather than a fixed `builder` template. | Done | builds/dot-7zo.13/brief.md:3–12 has the block; H103–106 rejects the diagram's template. Only .gitignore tracked in core (H04). |
| H25 | H107–109,180–181,191 | Remove external tmux launch/wait/pane helpers, board sender, foreman-wait and launch templates; run skills checks. | Open | builds/dot-7zo.3/report.md:91–99 inventories the old dependencies. agents/dev-root/AGENTS.md:39 changes policy but cannot prove deletion in another repo. |
| H26 | H109 | Preserve devserve preview ownership through launch environment. | Open | builds/dot-dev/report.md:34 discusses preview ownership, not an environment handoff test. |
| H27 | H110–111,179,213 | Switch orient to live hc/app labels plus ready tickets, branches and previews; drop unit/board/tmux reads. | Open | builds/dot-7zo.3/report.md:97–99 is the old inventory; agents/dev-root/AGENTS.md:25 states the boundary, not a live orient result. |
| H28 | H112–115 | Update shared and local guides and require `hc --skill`. | Done | agents/dev-root/AGENTS.md:39, AGENTS.md:41–49 and builds/dot-7zo.13/brief.md:4. |
| H29 | H117–152,212; V37–78,119–138 | Handle failed first sends, blocked/no-report builds, bounded retries, review returns and cleanup. | Open | builds/dot-dev/report.md:32–33,65 covers ordinary handoffs. V39–41,147–148 leaves checks unresolved. No full failure-path evidence here. |
| H30 | V39–41,76–80 | Run an optional statechart check on the transition table. | Open | V39 says not model-checked; V80 advises against formal checking. |
| H31 | H167–172,187–192; V84–117 | Prove scratch dispatch through close-out, labels, screenshot, no tmux/foreman and removal. | Open | builds/dot-7zo.2/report.md:90,119 covers individual capabilities. builds/dot-7zo.13/brief.md:21–23 is not the requested lifecycle transcript. |
| H32 | H173–174; V101–107 | Prove an owner-answer round trip in the scratch run. | Open | builds/dot-7zo.13/brief.md:10 specifies routing but does not record the round trip. |
| H33 | H175–178; V147–148 | Probe pi trust prompt status or prove the no-report fallback. | Open | V147–148 explicitly reports the probe inconclusive. |
| H34 | H38–42,182–183,189 | Leave foreman units disabled and release untouched. | Done | builds/dot-7zo.3/report.md:22 records all three inactive/disabled; H24,38–42 records the historical boundary. Current host and release contents not inspected. |

## Choices for you

Mark IDs to carry forward. Of 255 distinct rows, 89 are open, 84 done and 82 superseded. **Open** includes tests with no result in scope. It does not mean the test failed. A repeated checklist, timeline or quick win points to the same row. A shipped configuration is **Done** even where testing has its own open row. **Superseded** names the replacement or retired target.

| Open IDs | Recommendation |
|---|---|
| D03 | Retire the hand-maintained index. Link the archive once. Replace the stale prompt instructions (D04) in the same docs pass. |
| T06–09, T11, I09 | Keep one Mac verification checklist for the next available Mac. Check the actual tab renderer before tuning fonts. |
| T10 | Drop dynamic colors unless the Mac theme changes often. |
| T23–26 | Drop tmux persistence unless you still resume tmux after reboot. Avoid capturing pane contents by default. |
| T27 | Keep only if tmux stays a documented fallback. Fold into the shared key reference. |
| E01, E03–10 | Start with E08 and one Elixir example from E03. Check blink's current behavior before adding LuaSnip. Defer the other libraries and guide until you use them. |
| E14 | Test with a disposable database only if Dadbod is part of your workflow. No tracked connections. |
| E15–17 | Resolve the advertised but unwired test keys. I recommend removing the promise unless you want an editor runner. If yes, test without assuming tmux. |
| E18–19 | Drop both by default. One needs another plugin; Twilight already has a command. |
| E20–22 | Keep together only if you want to debug Mix tests or Phoenix interactively. |
| E23–24, E26–28 | Check inherited mappings before adding any. Keep only missing actions you use. Avoid the leader-pc collision. |
| E29–32 | Document the existing Projectionist commands if used. Defer new templates until a project supplies an example. |
| Z01–06 | Drop the prompt manager unless you need reusable prompts outside the house skills. |
| Z07 | Drop the generator. Project build commands differ; do not overwrite an existing Taskfile. |
| Z09–11 | Add previews to existing functions only if useful. Prefer Z10 for safer process selection. |
| Z12–13, Z19–22 | Drop tmux-only conveniences by default. |
| Z14–18, Z26 | Keep standard command behavior. Skip bulk branch deletion and automatic environment approval. |
| Z23–25, Z27 | Keep only shortcuts you would use regularly. Existing Mix aliases and `fcd` cover the nearby workflows. |
| I13, I16 | Correct the sync comparison. Skip a second, manually maintained action list in the banner. |
| G03, G05, G07, G15, G18, G24 | Keep WezTerm on Mac until you choose and test Ghostty there. Verify shell integration before changing defaults. Skip cosmetic overrides without a visible issue. |
| G14, G20–21 | Document shipped Omarchy keys and the copy-mode difference together. Note T20 and the nested Ctrl-S conflict (M62; config/herdr-app/keys.json:54–62). |
| B02, B09 | Check clean Omarchy cog availability. Look for existing isolated negative-test evidence before commissioning another test. Do not test in a live repo. |
| B15 | Retire the obsolete Codex commands and Beads skill together. Preserve protective ignores and the prohibition. |
| H08 | Check whether the owner already recorded live cutover. If not, retain one owner-controlled verification, not another implementation. |
| H25–27, H29, H31–33 | Ask the skills coordinator for existing evidence first. Carry forward only demonstrated gaps there. Don't recreate the migration in dotfiles. |
| H30 | Drop the optional formal check, consistent with V80. |

## What I could not verify

- No Mac was available. I could not verify Homebrew, bootstrap, links, fonts, blur, fullscreen, shell integration, clipboard or shortcuts on macOS. I did not run a Windows or Omarchy installation, benchmarks, editor plugins, database, services, CI, hook tests, terminal restarts or owner actions. This was read-only research. Historical results are attributed to their records.
- No personal files, session contents or ticket backlog were used as proposal sources. The assigned ticket and brief set scope. I checked tracked filenames for the archive count and report existence. No external skills checkout, user overrides or inherited plugin defaults were inspected. Absence from tracked files is not proof of absence on a machine. In particular, the Herdr acceptance rows are evidence gaps here, not findings that external work is unfinished.
- Scope S: the assigned brief's Goal names Omarchy and macOS only. AGENTS.md:22–49 and installer/platforms/omarchy.sh:37 document the replacement Linux environment. README.md:32 and setup.sh:15–34 still contain old platform references. WSL-only experiments are superseded, not completed or automatically proposed for porting. The brief lists two bases; `git rev-parse HEAD` returned `7fa905d1d7ea3aa2ff307075f6bbdf17e237d0ac` on `docs/dot-6el.14-roadmap-list`.
- Source key under `docs/`: R = ROADMAP.md, N = NEXT-STEPS.md, P = wsl2-performance-roadmap.md, C = clipboard-integration-test.md, G = ghostty-integration-plan.md, X = briefs/dotfiles-retro.md, H = specs/herdr-workspace.md, V = specs/herdr-workspace.design.md. Bare source numbers after a letter are line numbers, not IDs. README.md without a prefix is the root guide. Routine install commands, examples, exclusions and issue-free inventory statements are not separate backlog items.
- Evidence key: W = `config/wezterm/wezterm.lua`, M = `config/tmux/tmux.conf`, GH = `config/ghostty/house.conf`, K = `config/nvim/lua/config/keymaps.lua`. Under `config/nvim/lua/plugins/`, B = `blink-cmp.lua`, DB = `dadbod.lua`, J = `projectionist.lua`.
- A: `git grep -nE 'alias (tss|tsr|tp|cat|diff|gundo|gclean|tn|ta|tls|tks|iexc|mtc|mxd|envrc|cdp|init-task)=' -- aliases config/zsh zshrc` → no matches.
- Z: `git grep -nE '\.prompts|prompt\(|fgb\(|fer\(|tw\(|tmux-project' -- aliases config/zsh zshrc` → no matches.
- E: `git grep -niE 'luasnip|nvim-dap|vim-test|copilotchat|Gitsigns (next|prev|stage|reset|preview)' -- config/nvim` → no matches.
- F: `git ls-files 'config/nvim/snippets/*' scripts/init-taskfile.sh scripts/benchmark-wsl2.sh docs/baseline-performance.txt docs/snippet-guide.md installer/debian-setup.sh` → no output.
