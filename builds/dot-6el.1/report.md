# What to prune on Omarchy and macOS

1. The requested base has 591 tracked paths, including 23 tool directories and no `bin/` tree.
2. Retire the Windows copy task and Ubuntu bootstrap with their callers. Decide Mac WezTerm separately.
3. Keep tmux. Its server is running and its pane keys call a script in this repo.
4. All 17 home files link to the main checkout. A link alone does not prove a tool reads it.
5. Start with the nine items without active references listed at the end. No removals are approved by this report.

## Reading the inventory

Snapshot: 2026-12-13 (`date -I`). `git ls-tree -r --name-only 9972ba0` gives 591 paths, 283 distinct first-two-component entries, 263 files under config. The checkout is newer; see the delta below. `docket show dot-6el` and `docket show dot-6el.1` resolved in the main checkout only. They specify Omarchy and macOS, retaining tmux, with the owner choosing each change.

- **A** shared/any, **O** Omarchy, **M** macOS, **W** retired Windows/WSL including the Ubuntu path. W also covers native Ubuntu where the code tests the distribution rather than WSL.
- **T** `Taskfile.dist.yml`, **D** `taskfiles/dotfiles.yml`, **C** `taskfiles/ci.yml`, **G** `.github/workflows/ci.yml`. Numbers are lines. A bare colon refers to the item itself. Dates are `git log -1 --format=%as --no-merges 9972ba0 -- ITEM`, using the preceding substantive change for obvious bulk formatting, spelling or lint-only commits. This estimates last meaningful change, not use. Records use last path edit including merges.
- **+ / −** found / not found via Python `shutil.which` or `command -v` in the build PATH, including shims. **Linked** means `Path.is_symlink()` and resolved target matches the main checkout. **Other** exists but is not that link. **Absent** means no live target. Home links: D193–219. Agent links: D223–234. Tool directories: D238–286. Omarchy skips btop, hammerspoon, lazygit and wezterm; it replaces ghostty, nvim, tmux and the three Herdr directories. A replacement rule does not prove migration happened.
- `ps -e -o comm=` showed 14 zsh processes, a tmux server, herdr-app and herdr-core. Dates on cache, state and mod entries below are `stat` metadata in 2026. `test -ef` compared the pane helper and mod targets. No history or private file contents inspected.
- **Ø** no active literal caller found with `git grep -nIF TERM 9972ba0 -- . ':!CHANGELOG.md'`, discounting the item itself and historical mentions. This cannot rule out external consumers, automatic discovery or direct invocation. Installation or CI wiring counts as a reference, not proof of daily use. Risks assume removal without compensating changes.

## Shell, Git and home files

| Item | What it is | Evidence | Recommendation | Risk if removed |
|---|---|---|---|---|
| `zshenv` | A XDG paths and O environment | 2026-12-12; :1–4,22–23; linked, zsh+ | keep | Shell paths change |
| `zshrc` | A Interactive loader | 2026-12-13; :17–25,63–66,108–114; linked, zsh+ | keep | Modules and aliases vanish |
| `zinitrc` | A Plugin list with W note | 2026-12-13; zshrc:21; :69; linked, Zinit directory present | trim | Plugins stop loading |
| `aliases` | A Shortcuts, Debian fallbacks | 2026-12-13; zshrc:66; :158,217,231; linked, bat+ airmux+ | trim | Working shortcuts lost |
| `gitconfig` | A Git defaults and merge drivers | 2026-10-18; :41,93–102; linked, git+ | keep | Global behavior changes |
| `gitignore` | A Global exclusions | 2026-07-04; gitconfig:41; linked, git+ | keep | Local state may get staged |
| `gitmessage` | A Commit template | 2022-08-26; gitconfig:102; linked, git+ | keep | Commit prompts lost |
| `git/attributes` | A JS lockfile driver selection | 2022-06-15; :1–3; drivers gitconfig:93–99 but Ø git/attributes; absent at XDG Git target, git+ | ask | Manual setups lose merge rules |
| `ignore` | A Search exclusions | 2018-09-01; :1–16; scripts/test-dotfile-symlink.py:27 tests linking, not loading; linked, rg+ | ask | Search noise if consumed |
| `ctags` | A Custom tag patterns | 2018-08-04 before typo fix bef3262; :1–29,48–56; linked, ctags+ | ask | Custom symbols lost |
| `gemrc` | A RubyGems defaults | 2017-03-20; :2–7; .tool-versions:2; linked, gem+ ruby+ | keep | Install defaults change |
| `pryrc` | A Ruby console startup | 2022-01-22; D204; linked, pry− | ask | Console settings lost |
| `rspec` | A Color and random test order | 2014-04-09; :1–2; Ø .rspec; aliases:49–50 invoke tool only; absent, rspec− | remove | Manual users lose random order |
| `asdfrc` | M Legacy version-file switch | 2017-12-22; :1; Ø .asdfrc; absent, asdf− | ask | Manual Mac setup may rely on it |
| `hushlogin` | A Empty login silence marker | 2013-06-23; git ls-files -s empty blob e69de29; Ø hushlogin; absent | remove | Manual login banners return |
| `npmrc` | A npm save and lock defaults | 2025-11-18; :3–19; review personal default :22; linked, npm+ | trim | Dependency pinning changes |
| `prettierrc` | A Home formatting defaults | 2025-11-20; :2–7; linked, prettier− | ask | Other projects may change style |
| `stylelintrc` | A CSS indentation | 2018-08-04; :3–4; linked, stylelint− | ask | CSS lint changes |
| `markdownlint.jsonc` | A Markdown rules | 2025-12-04; markdownlint-cli2.jsonc:6; linked, markdownlint− | ask | Rules lost |
| `markdownlint-cli2.jsonc` | A CLI wrapper | 2025-11-21; :2–6; taskfiles/lint.yml:25–30; linked, markdownlint-cli2− | ask | Optional lint changes; check undotted reference against dotted home link |
| `psqlrc` | A SQL prompt, pager and output | 2026-12-13; :5–15,20–28; linked, psql+ | keep | Interactive SQL defaults lost |
| `.airmux.yml` | A Project tmux layout | 2025-11-22; :2–15; aliases:231; README.md:238; airmux+ tmux+ | ask | mux loses project layout |

## Tool directories

| Item | What it is | Evidence | Recommendation | Risk if removed |
|---|---|---|---|---|
| `config/zsh` | A Shell modules | 2026-12-13; zshrc:24–25 sources all 21; mise.zsh:6, asdf.zsh:5–16; linked, zsh+ mise+ asdf− | keep | Shell initialization breaks |
| `config/zinit` | A GitHub credential export helper | 2025-11-18; github.zsh:2–5; Ø github.zsh; outside zshrc:24 glob; linked, gh+ | ask | External sourcing may depend on it |
| `config/go` | A Go path helper | 2025-11-19; env.zsh:4–19; Ø go/env.zsh; outside zshrc:24 glob; .gitignore:27 telemetry; linked, go− | ask | External sourcing or generated state affected |
| `config/starship` | A Prompt theme | 2026-12-13; zshrc:108–114; linked, starship+; cache Nov 21 | keep | Prompt style reverts |
| `config/ripgrep` | A Search defaults | 2018-09-01; zshrc:63 explicitly exports path; linked, rg+ | keep | Search behavior changes |
| `config/bat` | A Pager and theme | 2023-07-08; config:1; aliases:158; taskfiles/bat.yml:6; linked, bat+; cache Nov 21 | keep | Preview theme lost |
| `config/carapace` | M/A Completion bridge and Git overlay | 2025-11-18; Brewfile:206; overlays/git.yaml:11; no activation found in zshrc, zinitrc or config/zsh; linked, carapace− | ask | Mac completions may regress |
| `config/cargo` | A Rust jobs, aliases and network options | 2025-11-18; config.toml:4–28; taskfiles/rust.yml:45 targets a different default location; linked, cargo+ | ask | Explicitly loaded settings lost |
| `config/python` | A pip defaults | 2025-11-18; pip.conf:1–19; Ø pip.conf; linked, pip+ | ask | Package install defaults if consumed |
| `config/pg_format` | M/A SQL formatting | 2025-11-18; pg_format.conf:1–5; Brewfile:66; linked, pg_format− | ask | Mac SQL style changes |
| `config/gh-dash` | A Dashboard and work profile | 2025-11-18; taskfiles/github.yml:6,24; linked, gh+; gh-dash− on PATH but extension passed test -x; Ø gh-dash/work | ask | Dashboard filters lost |
| `config/devserve` | A Preview definitions | 2026-12-13; apps.toml:1–2; tickets/dot-7zo.18.md:15; linked, devserve+ | keep | Preview discovery fails |
| `config/yamllint` | A YAML rules | 2026-12-12; C25 and G49 read directly; linked, yamllint+ | keep | Local and hosted lint fail |
| `config/nvim` | A Editor, plugins and pins | 2026-12-13; taskfiles/nvim.yml:6–25; C14; linked, nvim+; state directory Dec 12 | keep | Editor setup and restore break |
| `config/ghostty` | O/A Terminal includes and bindings | 2026-12-12; config:9–15; installer/platforms/omarchy.sh:37; linked, ghostty+ | keep | Terminal settings revert |
| `config/tmux` | A/W Multiplexer, pane and copy keys | 2026-12-13; tmux.conf:40,49–52,293–310; linked, server running, wl-copy+ | trim | Preserve pbcopy and wl-copy when dropping Windows branch |
| `config/wezterm` | M/W GUI terminal | 2025-11-23; Brewfile:7; wezterm.lua:13,205–227; D244 skip O; absent, wezterm− | trim | Mac terminal lost if removed wholesale |
| `config/hammerspoon` | M Window automation and bundled Spoons | 2025-11-18; taskfiles/darwin.yml:38–39; init.lua:1–5 loads three Spoons; Git tree 144 EmmyLua files of 150; D244 skip O; absent, hs− | ask | Mac window controls or reload break |
| `config/btop` | M/A Monitor | 2025-11-23; Brewfile:111; D244 skip O; other, btop+ | ask | Mac display settings lost |
| `config/lazygit` | M/A Git UI | 2025-11-18; Brewfile:121; D244 skip O; other, lazygit+ | ask | Mac UI settings lost |
| `config/herdr` | O Older multiplexer | 2026-12-13; AGENTS.md:41–46 calls it unused; D245; scripts/test-herdr-symlink.py:49–65; other, herdr+ | ask | Stale replacement rule or test; fallback lost |
| `config/herdr-app` | O Main UI, settings and two mods | 2026-12-13; D245–286; running; directory other, leader and copy links match main, settings and keys regular files Dec 12–13 | keep | Live mod links break |
| `config/herdr-core` | O Runtime exclusions only | 2026-12-13; .gitignore:1–6; D245; absent, hc+ and core running, no tracked config yet | keep | State could enter Git after linking |

## Bootstrap and automation

| Item | What it is | Evidence | Recommendation | Risk if removed |
|---|---|---|---|---|
| `setup.sh` | A/W Bootstrap dispatcher | 2026-12-12; :5–26; G165–169 | trim | Remove only Ubuntu route |
| `installer/lib` | A/W OS detection and shared setup | Both 2026-12-12; setup.sh:5,12; detect-os.sh:39–44; shared.sh:12–35 | trim | Keep O early exit and M terminfo |
| `installer/platforms/darwin.sh` | M Homebrew bootstrap | 2025-11-22; setup.sh:18; :20–34; brew− | keep | No Mac bootstrap |
| `installer/platforms/omarchy.sh` | O Task and terminal setup | 2026-12-12; setup.sh:26; :18,37; task+ ghostty+ | keep | No O bootstrap |
| `installer/platforms/ubuntu.sh` | W Ubuntu bootstrap | 2025-11-22; setup.sh:22; README.md:103; apt− | remove | Remove dispatcher too; loses native Ubuntu |
| `Taskfile.dist.yml` | A/W Task entry and doctor | 2026-12-13; :24–97,107–114,185–190,302–310; G153; task+ | trim | Dangling includes break Task |
| `taskfiles/dotfiles.yml` | A/W Install, sync, links, backup and hooks | 2026-12-13; T42,108,114; D65–80,115–172,187–311 | trim | Update paired callers with obsolete tasks |
| `taskfiles/apt.yml` | W Ubuntu and Debian packages | 2026-12-12; T84; D66,125,160; :24–34; apt− | remove | Update includes and calls |
| `taskfiles/wezterm.yml` | W Windows copy only | 2026-07-04; T94; D79,115,155; :10–23,40–41; M uses directory links | remove | Update both includes and calls |
| `taskfiles/asdf.yml` | M/W Manager and pinned tools | 2026-12-12; T24; D119–120,156; :9,26,37,47; asdf− | keep | Mac tool install fails |
| `taskfiles/mise.yml` | O Tool install | 2026-12-12; T90; D121,157; :5–12; mise+ uv+ | keep | Pinned tools missing |
| `.tool-versions` | A Editor, Ruby and check pins | 2026-10-16; :1–10; taskfiles/asdf.yml:37, mise.yml:12; mise+ ruby+ nvim+ | keep | Unpinned environments |
| `taskfiles/bat.yml` | A Rebuild theme cache | 2025-11-18; T27; D129,164; bat+ | keep | Theme unavailable |
| `taskfiles/brew.yml` | M Bundle and commit lock | 2025-11-18; T31; D124,159; :12–23; brew− | keep | Mac package sync lost |
| `Brewfile` | M Package list | 2026-12-13; taskfiles/brew.yml:14; G135 tolerates failure | keep | Mac installs lost |
| `Brewfile.lock.json` | M Tracked bundle output | 2025-11-22; taskfiles/brew.yml:11–22 names it; :24 looks like Brew syntax despite suffix | ask | Commit task still targets it |
| `taskfiles/ci.yml` | A Local checks and tests | 2026-12-13; T34; lefthook.yml:26; C6–50; shellcheck+ typos+ | keep | Commit gate breaks |
| `taskfiles/completions.yml` | A Generate and reload completions | 2025-12-04; T38; D134,172; :8,56,67; zsh+ | keep | Stale completions |
| `taskfiles/darwin.yml` | M OS defaults | 2025-11-22; T58; D116,170; :39 | keep | Mac defaults and Hammerspoon path lost |
| `taskfiles/fonts.yml` | M/W Fonts | 2026-12-12; T45; D123,169; :19–26,41 skips O; fc-cache+ | trim | Mac fonts lost if dropped |
| `taskfiles/github.yml` | A Extensions and optional merges | 2025-11-18; T49; D132,168; :6–11,42,55–56; gh+ | trim | Keep extensions separate from merge shortcuts |
| `taskfiles/nvim.yml` | A Restore pins vs update | 2026-12-13; T61; D130,165; :25–42; nvim+ | keep | Restore breaks |
| `taskfiles/pacman.yml` | O Packages | 2026-12-13; T87; D126,161; :17; pacman+ | keep | Missing system dependencies |
| `taskfiles/shell.yml` | A Set default shell | 2025-11-18; T77; D112; :6,24; zsh+ | keep | Login shell unchanged |
| `taskfiles/tmux.yml` | A TPM plugin lifecycle | 2026-12-13; T81; D131,166; :22–61; tmux+ | keep | Plugins unavailable |
| `taskfiles/zinit.yml` | A Plugin manager install and update | 2025-11-18; T97; D117–118,167; zshrc:17–21 | keep | Shell setup breaks |
| `taskfiles/lint.yml` | A Optional lint and alternate formatters | 2025-11-19; T55; :6–11,43–66; not C run; stylua+ shfmt+ prettier− | ask | Manual checks lost |
| `taskfiles/elixir.yml` | A asdf and Hex recipes | 2026-06-11; :6–31; Ø elixir.yml in active includes; elixir+ asdf− | remove | Direct taskfile users only |
| `taskfiles/erlang.yml` | A asdf and Erlang recipes | 2026-06-11; :6–25; Ø erlang.yml in active includes; erl+ asdf− | remove | Direct taskfile users only |
| `taskfiles/ruby.yml` | A asdf and gem recipes | 2026-06-11; :6–36; Ø ruby.yml in active includes; ruby+ asdf− | remove | Manual gem setup, not Ruby pin |
| `taskfiles/go.yml` | A Optional Go recipes | 2026-06-11; T52; :6–29; outside D install; go− | ask | Manual Go setup lost |
| `taskfiles/node.yml` | A Optional Node recipes | 2026-06-11; T64; :6–37; outside D install; node+ npm+ | ask | Global tool setup lost |
| `taskfiles/python.yml` | A Optional Python recipes | 2026-06-11; T67; :6–40; outside D install; python3+ | ask | Manual Python setup lost |
| `taskfiles/rust.yml` | A Rust tools and shared cache | 2026-12-13; T70; :6,33,37–45 includes airmux; cargo+ rustc+ sccache+ | trim | Keep cache and tool recipes apart from asdf |
| `taskfiles/zig.yml` | A Optional Zig and language server recipes | 2026-06-11; T73; :6–52; outside D install; zig+ zls− | ask | Manual editor setup lost |

## Scripts and backups

| Item | What it is | Evidence | Recommendation | Risk if removed |
|---|---|---|---|---|
| `scripts/banner.sh` | A Animated install banner | 2025-11-22; T107,113,348; :3–26 | ask | Cosmetic, remove callers too |
| `scripts/commit_changed_file.sh` | A Conditional commits | 2025-11-18; taskfiles/brew.yml:21 and nvim.yml:31; git+ | keep | Lock updates fail |
| `scripts/nvim-check-lock.lua` | A Verify installed pins | 2026-12-13; taskfiles/nvim.yml:25; nvim+ | keep | Restore check lost |
| `scripts/nvim-update.sh` | A Explicit editor update | 2025-11-18; taskfiles/nvim.yml:36–42; nvim+ | keep | Update target breaks |
| `scripts/postgres-role.sh` | O DB login provisioning and doctor | 2026-12-13; T136,312; psql+ | keep | DB setup and checks break |
| `scripts/profile-completion.zsh` | A Manual completion profiling | 2025-11-22; config/zsh/completions.zsh:97 comment; AGENTS.md:55–56; zsh+ | ask | Diagnostic lost |
| `scripts/term.sh` | M/W Install tmux terminfo | 2025-11-21; installer/lib/shared.sh:18–29 skips O; :5–9; tic+ | keep | Mac color support at risk |
| `scripts/test-dotfile-symlink.py` | A Scratch link regression test | 2026-12-13; :1; builds/dot-oqs/report.md:21; python3+ task+ | keep | Miss link regressions |
| `scripts/test-herdr-symlink.py` | O Scratch state preservation test | 2026-12-13; :1,48–78; builds/dot-7zo.13/report.md:35; python3+ task+ | keep | Miss state loss |
| `scripts/test-postgres-role.sh` | O Scratch DB role test | 2026-12-13; :2–7; builds/dot-ttt.33/report.md:9 | keep | Miss role regressions |
| `scripts/tmux-smart-select-pane.sh` | A Navigation helper | 2026-10-19; config/tmux/tmux.conf:49–52; helper path matches main by inode | keep | Pane keys fail |
| `scripts/truecolor-test.sh` | A Manual color test | 2022-04-24 before lint d8f0a29; config/tmux/tmux.conf:24 comment | ask | Diagnostic lost |
| `backup/README.md` | O First run and recovery | 2026-12-13; :7,42–57; D89–102; restic− | keep | Recovery instructions lost |
| `backup/config.example.toml` | O Private config template | 2026-12-13; backup/README.md:11–12 | keep | Harder to provision |
| `backup/routine.py` | O Backup and verification | 2026-12-13; D99; service:7; backup/README.md:42–50; python3+ restic− rsync+ | keep | Backup install fails |
| `backup/routine-backup.service` | O One-shot runner | 2026-12-13; D100; :3–7 | keep | Scheduled run fails |
| `backup/routine-backup.timer` | O Nightly schedule | 2026-12-13; D100–102; :6–7; systemctl --user is-enabled and is-active returned not-found and inactive | keep | No scheduled backups |
| `backup/test_backup.py` | O Scratch backup tests | 2026-12-13; C42–50 discovery; python3+ | keep | Coverage lost |

## Checks, tools and agents

| Item | What it is | Evidence | Recommendation | Risk if removed |
|---|---|---|---|---|
| `.github/workflows` | A CI on push and PR | 2026-12-12; ci.yml:3–6,31–32,44–190 | keep | Hosted checks lost |
| `.github/config` | A Old RuboCop action settings | 2022-09-06 before bulk format; rubocop_linter_action.yml:1; Ø rubocop_linter_action; no config/rubocop tree; rubocop− | remove | External workflow only |
| `.gitmodules` | A Old vifm colors declaration | 2021-08-29; :1–3; git ls-files -s has no mode 160000; Ø .gitmodules | remove | No current gitlink |
| `.gitignore` | A Repository state exclusions | 2026-12-13; :27; AGENTS.md:17–19; git+ | keep | State may enter Git |
| `.ignore` | A Local search skips | 2025-11-18; :3–6; keep Spoons, no iterm tree; rg+ | trim | Search noise |
| `.gitleaks.toml` | A History scan policy | 2026-10-16; G31–32; D297; gitleaks+ | keep | Scan fails or changes |
| `.gitleaksignore` | A History baseline | 2026-10-16; G31; AGENTS.md:57 | keep | Old findings resurface |
| `lefthook.yml` | A Commit checks | 2026-12-13; :6–26; D304–311; lefthook+ cog+ | keep | Checks lost |
| `dprint.json` | A Local formatting policy | 2026-10-16; C8; D302; lefthook.yml:6–17; dprint+ | keep | Format gate changes |
| `.typos.toml` | A Local spelling exceptions | 2026-12-13; C21; :27,36; typos+ | keep | Local false positives |
| `.editorconfig` | A Editor whitespace rules | 2022-10-13; G185–190; editorconfig-checker− | keep | Formatting drift |
| `.codespellrc` | A Hosted spelling settings | 2025-11-18; G115–122; :2–5; legacy paths; codespell− | trim | Hosted exceptions differ from local typos |
| `.codespellignorelines` | A Excluded spellcheck lines | 2025-11-18; .codespellrc:5 | keep | Missing exclusion file |
| `stylua.toml` | A Lua style | 2022-04-24; G61–66; taskfiles/lint.yml:54; stylua+ | keep | Style drift |
| `.styluaignore` | A Skip vendored Spoons | 2025-11-18; :1–2; G66 | keep | Third-party formatting failures |
| `.prettierrc.json` | A Project Ruby plugin and style | 2023-03-27; :2–6; taskfiles/lint.yml:65–66; package.json:1–5 has no deps; prettier− | ask | Optional formatting changes |
| `.vscode/settings.json` | A Workspace spelling settings | 2018-08-05 before bulk format; :2–10; editor discovery only; code− | ask | Spell coverage lost |
| `renovate.json` | A Dependency bot policy | 2025-11-19; :3–8 disables asdf manager; renovate− locally | ask | Bot defaults change |
| `.release-please-manifest.json` | A Release state 13.1.0 | 2025-11-22; :2; README.md:171; G lists checks only; release-please− locally | ask | External release job may depend on it |
| `package.json` | A Private metadata 2.4.3, no scripts | 2025-11-21; :1–5; config/nvim/lua/plugins/projectionist.lua:65 generic pattern; npm+ | ask | Package root detection changes |
| `version.txt` | A Old release number 12.4.0 | 2023-10-02; :1; Ø version.txt; compare manifest:2 | remove | External release reader only |
| `CHANGELOG.md` | A Release history, metadata only | 2025-11-22; AGENTS.md release output note; git log subject bump 13.1.0; content excluded | keep | Public release record lost |
| `.agents/skills` | A Legacy Beads skill and descriptor | 2026-10-16; AGENTS.md:89–91 prohibits use; Git tree beads only; pi+ | remove | Retired workflow disappears |
| `.codex/config.toml` | A Enables project hooks | 2026-10-16; :1–2; paired with hooks.json; codex+ | remove | Check for other hooks before removing toggle |
| `.codex/hooks.json` | A Four legacy Beads events | 2026-10-16; :7,19,31,43; AGENTS.md:91; codex+ | remove | Retired callbacks disappear |
| `agents/claude-hooks` | A Shell, branch and approval guards plus tests | 2026-12-13; D228–234; C27–40; linked, claude+ python3+ | keep | Safety checks and tests lost |
| `agents/dev-root` | A Shared workspace rules | 2026-12-13; D223–227; AGENTS.md linked, pi+ claude+ | trim | Keep rules, update platform advice |
| `agents/README.md` | A Agent setup notes | 2026-12-13; git log subject on merge approval; D223–234 | keep | Setup knowledge lost |
| `AGENTS.md` | A/W Repo instructions | 2026-12-13; :4,41–46,89–91,102–105; pi+ | trim | Lose safeguards for live config |
| `CLAUDE.md` | A Agent entry link | 2026-10-16; git ls-files -s mode 120000; AGENTS.md:4; claude+ | keep | Rules no longer discovered via link |
| `docket.toml` | A Tracker prefix and doc policy | 2026-12-13; :1–5; lefthook.yml:6–17; docket+ | keep | Tracker and checks affected |

## Reader documentation and assets

| Item | What it is | Evidence | Recommendation | Risk if removed |
|---|---|---|---|---|
| `README.md` | A/W Setup and usage | 2026-12-13; :32–38,56–59,103,171,225,238 | trim | Setup entry lost |
| `installer/README.md` | A/W Bootstrap guide | 2026-12-12; AGENTS.md pointers; setup.sh:5–26 | trim | Missing platform instructions |
| `KEYBINDINGS.md` | A/W Key reference | 2025-11-24; :84,102; config/ghostty/house.conf:2 | trim | Keep window keys, fix clipboard text |
| `LICENSE` | A Distribution terms | 2014-01-27; git ls-tree 9972ba0 LICENSE | keep | License terms unavailable |
| `logo.svg` | A Branding asset | 2022-04-25 before bulk format; Ø logo.svg | remove | External embeds break |
| `screenshot-wsl2.png` | W Old desktop image | 2025-11-22; README.md:58–59 | remove | Remove embed too |
| `screenshot_darwin.png` | M Desktop example | 2025-11-22; README.md:56 | ask | Mac preview lost |
| `docs/README.md` | A Session index | 2025-11-22; :1,36; AGENTS.md pointers | trim | Historical navigation lost |
| `docs/briefs` | A Retro assignment | 2026-10-16; dotfiles-retro.md:20,31; .gitleaksignore:2 cites resulting session | keep | Decision context lost |
| `docs/sessions` | A/W 34 historical investigations | 2026-12-13; AGENTS.md pointers; .gitleaksignore:2 | keep | Lose prior evidence |
| `docs/specs` | A Herdr workspace design and spec | 2026-12-12; herdr-workspace.design.md:1–15; Git tree | keep | Design history lost |
| `docs/ROADMAP.md` | A/W Mixed backlog | 2025-12-04; :689,1007–1038; docs/NEXT-STEPS.md:75 | trim | Preserve unresolved non-WSL items |
| `docs/NEXT-STEPS.md` | W Performance checklist | 2025-11-23; :27–47,65–68; named benchmark absent from Git | remove | Old checklist lost |
| `docs/clipboard-integration-test.md` | W Clipboard procedure | 2025-11-23; :1; docs/ROADMAP.md:1016 | remove | Historical procedure lost |
| `docs/wsl2-performance-roadmap.md` | W Optimization plan | 2025-11-23; :1; docs/ROADMAP.md:1038 | remove | Historical plan lost |
| `docs/ghostty-integration-plan.md` | M/W Parked trial | 2026-07-04; :1,8,30 vs installer/platforms/omarchy.sh:37 | trim | Keep unresolved Mac decisions |
| `docs/post_install.md` | A Old prompt setup | 2025-11-22; :5–13 contradict zshrc:108–114; docs/README.md:36 | trim | Preserve other setup steps |

## Tracker records

These are shared records, not installed tools. The inventory groups identical decisions by path and date. Evidence: `git ls-tree -r --name-only 9972ba0` and `git log -1 --format=%as 9972ba0 -- PATH` for each second-level path. IDs below omit `dot-`. Tracker policy: docket.toml:1–5, AGENTS.md:102–105, lefthook.yml:6–17. Docket is present and the two map reads succeeded in the main checkout.

| Item | What it is | Evidence | Recommendation | Risk if removed |
|---|---|---|---|---|
| `builds/` | A 48 briefs, reports and supporting files in 28 ticket directories | 2026-12-12: 7zo.1, .2, .3, .11, .14; ttt.8–11; vi4.1–5, .11. 2026-12-13: 5ua, 7zo.13, 7zo.16, dev, ie2, iwl, k3h, oqs, q7n, s3c, ttt.32, ttt.33, v8o | keep | Lose evidence including manual test results |
| `tickets/` | A 97 ticket records | 2026-10-18: 2i1. 2026-12-13: 4at, 7w4, 7zo.13, 7zo.15–18, dev, iwl, k3h, kxk, oj7, oqs, q7n, s3c, sm9, t2c, ttt.19, ttt.30–33, v8o, vcx, vi4, w9p, wl0. All other base tickets: 2026-12-12 | keep | Lose dependencies, decisions and history |
| `questions/` | A 12 decision records | All dot-q Markdown files 2026-12-13; AGENTS.md:62–65 | keep | Lose approval trail |
| `notes/` | A Research on coordinator per initiative and runner revisit | Both 2026-12-13; respective headings :1 | keep | Lose design context |

### Checkout differences

`git rev-parse --short HEAD` gave `7fa905d`, not the requested `9972ba0`. `git diff --stat 9972ba0 HEAD` showed 12 paths, all on 2026-12-13. Five edits: AGENTS.md, lint-approval.py and its test, config/devserve/apps.toml (second app at line 14), taskfiles/ci.yml (Stop hook test at 39–40, dependency at 63). Keep these with their parent features. `git diff --name-only --diff-filter=A 9972ba0 HEAD` accounts for the other seven, bringing the checkout to 598 tracked paths.

| Item | What it is | Evidence | Recommendation | Risk if removed |
|---|---|---|---|---|
| `agents/claude-hooks/recorded-asks.py` and `test_recorded_asks.py` | A Stop reminder and regression test | HEAD AGENTS.md Stop hook section; C39–40,63; linked directory, python3+ | keep | Reminder and coverage lost |
| `builds/dot-o0t/` | A Brief and report | HEAD added paths, two files | keep | Evidence lost |
| `tickets/dot-509.md`, `tickets/dot-o0t.md`, `tickets/dot-w6t.md` | A Tracker records | HEAD added paths, three files | keep | Decision history lost |

## Choices for you

1. **Does the Mac still use WezTerm?** Keep the config and Brew cask until checked. Drop the Windows-only task and WSL branches independently. Remove Ubuntu detection, bootstrap, apt includes and calls together. Keep the Mac and Wayland copy branches.
2. **Which Mac tools still need your settings: Hammerspoon, btop, lazygit, Carapace or pgFormatter?** Keep each pending a Mac check. Verify the three Spoon loads before touching the 144-file EmmyLua bundle. Keep asdf until the Mac tool manager changes. Drop the unlinked asdfrc only if no manual setup needs it.
3. **Do you launch the project with mux or need the old Herdr multiplexer as a fallback?** Keep tmux and its pane helper. Retire the layout and alias if unused. For old Herdr, change the replacement rule and link test together. Leave app and core alone.
4. **Is the gh-dash work profile still useful?** Keep the extension and default profile. Retire the work file if nobody selects it manually. Drop merge shortcuts if approvals now cover that work.
5. **Do you source the Go or GitHub helper outside this repo, or explicitly load Cargo, pip, Git attributes or home search ignores?** Keep only confirmed readers. Do not activate the credential helper just to test it.
6. **Which editor and language defaults should follow you across projects?** Retain ctags if symbol navigation uses it. Drop unused Pry, CSS, Markdown, Prettier and VS Code defaults individually after checking editor integrations. Update D193–209 before retiring linked sources. Existing links need a separate migration.
7. **Do you run standalone Go, Node, Python, Zig, lint or asdf recipes?** Keep only commands you call. Preserve Rust cache setup separately. The three unimported recipes can go unless invoked by filename. Keep the banner and two manual diagnostics only if useful.
8. **Is backup rollout still planned?** Keep the whole set pending a verified restore. The timer was inactive here. That does not show that the backup plan is obsolete.
9. **Are Renovate or release jobs configured outside the repo?** Confirm before removing bot policy, release manifest or package metadata. Keep release history. Check what Mac brew actually writes before changing the lock and commit task.
10. **Is the Mac screenshot current?** Keep only if representative. Retire WSL instructions, correct the prompt guide and keep historical sessions distinct from current instructions.

## What I could not verify

No Mac was available. I did not inspect external bot settings, private startup overrides, shell history, plugin launches, backup contents or hook registrations. File dates and PATH do not show frequency. Hosted CI definitions are not run results. I did not run install, sync, link tasks or CI. This is a read-only inventory, not a compatibility test. No outside facts were needed. I excluded the changelog from content searches and did not open it.

## Decision lists

- **Clearly live:** shell load chain, Git defaults, Ghostty and tmux integration, Herdr app mods and core, editor restore, preview registry, platform dispatch for O/M, Task includes, Git hooks, CI inputs and Docket records. See the link, process and caller evidence above. Backup is wired but its timer is not active here.
- **Clearly dead in the active repo graph:** `.gitmodules` for the missing vifm tree, `.github/config/rubocop_linter_action.yml`, `logo.svg`, `version.txt`, `hushlogin`, `rspec` settings and the unimported `taskfiles/elixir.yml`, `taskfiles/erlang.yml`, `taskfiles/ruby.yml`. No active reference found. WSL and Beads are retired but still referenced, so remove callers first.
- **Unclear:** Mac-only choices, optional layouts and profiles, manual loaders and recipes, editor defaults, manual diagnostics, backup rollout, external automation and screenshot currency. The questions above give the recommended decision for each.
