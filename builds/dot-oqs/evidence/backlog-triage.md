# Backlog triage · 2026-12-13

| Ticket | Title (short) | Age | Class | Reason |
|---|---|---:|---|---|
| dot-4at | zsh formatting | 58d | PR | In a pull request, #21 |
| dot-5ua | Follow Omarchy theme | 21d | PR | In a pull request, #20 |
| dot-7zo | Herdr workspace epic | 0d | D | Approved plan; 13/14 closed, live config swap left |
| dot-7zo.13 | Track Herdr config | 0d | D | Ryan must close and reopen the app |
| dot-dev | Open Factory blueprint | 0d | Report | Research in builds/dot-dev/ |
| dot-ie2 | Coordinator per initiative | 0d | C | Existing space model differs; Ryan deferred this |
| dot-k3h | Bound cht.sh download | 22d | PR | In a pull request, #21 |
| dot-kxk | Starship | 0d | PR | In a pull request, #19; tracker in progress |
| dot-om7 | Omarchy platform epic | 22d | D | 9/9 closed; fresh install and parity not established |
| dot-oqs | Work fork ports | 21d | C + PR | Guard in a pull request, #21; decide what else travels |
| dot-q7n | Neovim lock pins | 22d | PR | In a pull request, #22 |
| dot-t2c | TPM path | 22d | PR | In a pull request, #21 |
| dot-ttt | Machine conversion epic | 21d | D | 28/31 closed; sign-off still matters |
| dot-ttt.19 | Encrypted documents | 21d | D | Vault exists per notes; routine backup unresolved |
| dot-ttt.30 | Metadata and subtitles | 20d | D | Music pass recorded; coverage and final manifests outstanding |
| dot-ttt.31 | Merge disc rips | 20d | D | Moves verified in notes; identification needs Ryan |
| dot-vcx | committed.toml | 58d | PR | In a pull request, #21 |
| dot-vi4 | Local tracker design epic | 0d | A | 14/14 closed; approved design and build handoff exist |
| dot-w9p | pspg | 22d | PR | In a pull request, #21 |
| sk-0ec | Consolidate foreman rules | 27d | E | Original rule list missing; service rules retired |
| sk-3iq | Track Pi extras | 55d | C | Named local files absent; decide whether to recover elsewhere |
| sk-5m8 | Relay mailbox | 55d | A | Herdr replaced the tmux path |
| sk-7on | Cleanup re-list failure | 54d | B | Diagnostic lost; lock theory contradicted by code |
| sk-81s | House skills epic | 59d | A | Cutover complete; close optional decision first |
| sk-81s.8 | Weekly skills sync | 59d | A | Ryan explicitly chose manual upkeep |
| sk-9rl | Protect docket lint config | 0d | C | Needs an owner-controlled approval path |
| sk-9ro | devserve epic | 56d | D | 2/3 closed; real dispatch proof outstanding |
| sk-9ro.3 | Browser checks via devserve | 56d | D | In progress; need a registered non-parked app |
| sk-clh | Retire slice-loop | 55d | C | Work checkout missing here; decide scope |
| sk-d88 | Board priority overrides | 53d | A | Board is parked; no live overlay allowed |
| sk-eqk | Schedule intervention report | 55d | C | Private transcript retention and report location need consent |
| sk-i4k | SkillOpt epic | 56d | E | Research only; no benchmark, scores or child tickets |
| sk-jy8 | This week summaries | 53d | A | Parked consumer; projection ticket still open |
| sk-l6u | Review pstack changes | 44d | B | Pinned diff available; review only |
| sk-os0 | One card per interview round | 27d | C | Cards retired; two interview rules still differ |
| sk-osk | Full pstack sync | 45d | A | Pin and catalog settled; remaining review is sk-l6u |
| sk-qvy | Isolate preview test rows | 54d | B | Shared fixture returns foreign previews |

**37 active records.** `foreman ls --json` in dotfiles (109789d: 18 open, 1 in progress) and utils/skills (f83e157: 17 open, 1 in progress). Age is calendar days since `created`. A = close as done or obsolete; B = unattended with limits below; C = Ryan decision; D = Ryan present; E = missing scope. PR and report entries come from the brief, not a new review. No ticket changes. Evidence below uses the named checkout unless noted. `git log --oneline -- <path>` identifies relevant changes; branch work is not counted as shipped.

## Dotfiles

**dot-7zo / dot-7zo.13.** `git ls-files docs/specs` shows `herdr-workspace.md` (approved Dec 12) and its design pack, commit 0d5a08f. The planning deliverable exists. The other children include editor routing and cleanup (.11/.12, ed5ffcc) and package installation (.14, see `taskfiles/pacman.yml:42–46`). The skills side closed sk-fol. Keep the parent through the live proof: `git ls-files 'config/herdr*'` shows just five files under app mods, including both leader and copy (0294a0f, 06a5ef5). `taskfiles/dotfiles.yml:219` replaces only ghostty, nvim and tmux. No Herdr section in root AGENTS.md. The latest ticket note overrides the original exclusion of customized keys.json. With Ryan, preserve both mods, back up the live folders, allow-list user files only, and swap all three folders with the app closed. Check links after relaunch, change one setting, inspect the exact diff and tracked paths, confirm telemetry off and theme following, run leaks and CI. Stop on a broken link. Do not have a builder quit Herdr.

**dot-ie2.** `builds/dot-7zo.2/report.md`, workspace spec decisions on launch and templates, and skills `dispatch/SKILL.md:78–116` show a coordinator parent, a space per build, ticket labels, address-based replies and recovery from loop records. These do not settle grouping multiple builds under one initiative, ownership after restart, or cost per extra coordinator. The ticket explicitly says later. No new live probe needed now.

**dot-om7.** `foreman ls --json` close reasons .1, .5, .6, .7 and .9 record setup exit 0, clean **login** `zsh -lic`, Wayland clipboard, linked Neovim and doctor/CI on Omarchy. `setup.sh:16–26` still separates Darwin, Ubuntu and Omarchy (5ce828f); 01c061d supplied terminal/editor config. Routing is not a regression test. No evidence here for a clean-room install of current master, exact non-login `zsh -ic 'echo ok'`, interactive Neovim or unchanged WSL/mac behavior. Use disposable fresh environments and compare shell output, tmux, editor and platform-specific links before claiming parity. Don't reinstall on this machine.

**dot-oqs.** Guard handled in #21. `git diff e01b0f6..work/master -- config/tmux config/zsh/git.zsh config/ghostty config/wezterm` shows a Ghostty terminal-features line, a different Ghostty config, WezTerm deletion and `gc`/`gct` changes (work 3e9c7b2). Current `config/tmux/tmux.conf` lacks that features line; `config/ghostty/{config,house.conf}` already exist (01c061d). `taskfiles/dotfiles.yml` skips WezTerm only on Omarchy and still calls its task; e14040a covers WSL keybindings. No current `config/zsh/git.zsh`. Don't import a work config wholesale, work identity, socket or role. If approved, limit the port to the tmux line and test RGB, styled underlines and hyperlinks in Ghostty plus a non-Ghostty terminal.

**dot-ttt / .19 / .30 / .31. Ticket text only.** `foreman ls --json` shows .27 records the final Windows conversion and boot change, .28 translated-manifest checks on all three copies. Neither establishes present backup health or final user sign-off. No drive, personal file, inventory or manifest was inspected.

- **.19:** Nov 23–24 notes record a self-tested locked vault, verified encrypted mirror and additive backup refresh. They do not establish a recurring encrypted backup, restore check or disposition of every readable original. Agree retention and test restoration with Ryan. Prior approval for specific removals is not blanket permission.
- **.30:** .28 is closed. Notes record repaired login, recurring subtitle downloads, tag pass, restoration and verification after a tool deleted 13 tracks, and approved music backup refresh. Don't repeat the pass. Review remaining subtitle gaps, missing covers and unmatched items, reconcile file lists and refresh both manifests after acceptance. No inference from elapsed download time.
- **.31:** Notes record library removal, journals and 1,387 checksum matches on each copy. Four series recognized; one still absent and unknown-year matches suspect. Have Ryan identify those first, then use that result for .30. Do not repeat the moves. Close the parent only after remaining exceptions and copies are signed off.

**dot-vi4 — close: “Design approved and handed off to docket; implementation tracked there.”** `foreman ls --json` shows all 14 children closed, .14 replacing the Herdr mod with GPUI. In `~/dev/utils/docket`, `rg '^Status:' docs/specs/docket.md` shows Ryan's Dec 12 approval, `ls docs/specs` shows the spec and `docket.design.md`, and `git ls-files 'tickets/*' | wc -l` returns 22. `git log --oneline -- docs/specs` includes e5679ed and f66d007 refining the design. This is evidence of handoff, not a review of docket tickets or a claim that implementation is finished.

**Already handled.** #21 groups dot-k3h, dot-t2c, dot-vcx, dot-w9p, dot-4at and the dot-oqs guard. #22 covers dot-q7n, #20 dot-5ua, #19 dot-kxk. Use `builds/dot-dev/` for dot-dev; research alone doesn't decide the consumer.

## Skills

**sk-0ec.** Neither cited foreman retro path under `~/dev/{,utils/}foreman/notes/` exists here. `git log -- notes/2026-11-13-retro-coordinator-workflows.md` in utils/foreman returned nothing. Skills 5db2b62 and 21ada29 parked and removed service workflows. `skills/foreman/SKILL.md:91` is offline-only. `git diff --name-only HEAD...feat/docket-cutover` includes foreman, dispatch and orient. Need the exact surviving offline rules, their duplicate locations and authority to remove copies outside skills. Reconcile after cutover; don't reconstruct service instructions from memory. Baseline `python3 -B scripts/check.py`: 68 skills, ~2468/2500, zero errors; that cannot prove uniqueness.

**sk-3iq / sk-clh.** `ls ~/.pi/agent/{extensions,prompts}` found only omarchy under extensions and no prompts directory. The named initiative and relay launchers are absent. `scripts/link.py` (bd0685c) links skills, not those Pi files; `git ls-files pi` shows house-guard. No basis for claiming a fresh Pi reload restores them. `test -e` also found no `~/dev/work/.git`, CLAUDE.md, slice-loop, slice-reviewer or builder rules at the ticket paths. This says nothing about a separate work machine. Current dispatch already has a loop record, review cap and recovery, not proof of all old approval gates. Don't recreate or delete private work tooling here.

**sk-5m8 — close: “Superseded by sk-fol; dispatch uses hc, not pi-window.”** `git log --oneline -- skills/dispatch` includes c9b10b4 and 21ada29. `rg -n 'hc run|hc send|hc wait' skills/dispatch/SKILL.md` finds launch via argument, addressed messages and native waits. `git ls-files skills/dispatch/scripts` has no pi-window or pi-wait. `foreman ls --json` records the watched run on sk-fol.1 and transport deletion on .3. No claim of mailbox delivery guarantees.

**sk-7on.** See build 3. `skills/devserve/scripts/devserve:558–577` returns from `ls` before taking the lock. `preview-cleanup.py:12–13,80–90` captures stderr but prints only the exception. A `python3 -B` run via `runpy.run_path` with mocked `subprocess.run` (owned listing, successful down, failed listing with stderr `diagnostic`) exited 1 after three calls and omitted the diagnostic. That proves the reporting defect, not the live race. 7bbf3c7 fixes absent app config, not a demonstrated drop race.

**sk-81s.8 — close: “Ryan chose user-triggered weekly report-only upkeep on Oct 18; no scheduled agent.”** `foreman ls --json` shows that explicit last note and closed blockers .6/.7. `rg -n 'Report|sync.py' skills/skills-sync/SKILL.md` shows the manual report path. `git log --oneline -- scripts/sync.py` includes 57cd060 retiring the old tracker fallback. Do not copy the obsolete tracker commands from the proposal.

**sk-81s — close after .8: “House set cut over; optional scheduling settled separately.”** `foreman ls --json` counts 13 closed of 14 and records both harnesses checked on .7. `python3 -B scripts/link.py` returned 0 actions (dry run); `ls -l ~/.{agents,claude}/skills/flow` resolves both to this repo. `python3 -B scripts/check.py` returned zero errors within budget. Catalog, flow and sync exist; 57cd060 superseded the original tracker choice. No fresh harness restart claimed.

**sk-9rl.** Docket spec decision 4 and `builds/docket-dnc.1/report.md:66–94` require staged-tree checks and external approval. `rg 'Cargo.toml|lint|docket'` in dotfiles `agents/claude-hooks` and skills `pi/house-guard/index.ts` found no lint guard; 76fecaa and 16ced63 concern dependency removal, not lint. Merge approval work is distinct. After Ryan decides, test every listed case through both entry points in isolated repos, including denied protected edits, allowed dependency-only edits, exact workspace inheritance and mismatched staged/working content. Don't mark the upstream acceptance line on unit tests alone.

**sk-9ro / sk-9ro.3.** `docs/specs/devserve.md:15,30,41` excludes stable installation, adopts dispatch previews and requires a real browser run with no residual preview or DB. `foreman ls --json` shows .1/.2 closed; .2 proves a sheet launch, not dispatch. adbeffa added the brief and cleanup; `skills/dispatch/SKILL.md:58,140–144` now distinguishes build owners from retained `try-it-<ticket>` previews. `builds/sk-fol.1/report.md:71` says no preview started. Gate green above, but check 6 unproven. Use the next authorized registered non-foreman app, record URL, browser result, owner and database, then verify both unit and DB gone at the correct close-out point. Do not revive the parked app or install stable releases for this check.

**sk-d88 — close: “Foreman overlay integration retired with the board; no live-board test.”** `git log --oneline --grep=fm-c2w.30` in utils/foreman shows eba508a closing the deployed predecessor. `rg 'overlay|Jump to front' skills/{orient,dispatch}/SKILL.md skills/dispatch/scripts/ready-repos.py` returns no matches. `rg 'offline|service' skills/foreman/SKILL.md` shows the prohibition at line 91. 8ea2a25 moved orient to hc; the requested live overlay is no longer an allowed dependency. A future tracker priority feature needs its own contract.

**sk-eqk.** `skills/analyze-sessions/SKILL.md:18,39–47` (d9d5741) says extraction accumulates messages, judgment remains manual, and output goes in the current workspace, not necessarily work. `git ls-files '*weekly*' '*timer'` found no tracked schedule in either repo. No host scheduler or transcript inspection. Need consent for persistent extraction, report audience/path, and notification mechanism. Don't assume the old deletion interval applies.

**sk-i4k.** No children. `git ls-files '*skillopt*'` finds a brief and `research/skillopt.md` (69df41c), not an experiment. Research proposes 12 seeded code-review fixtures split 4/4/4, one candidate, manual Claude run with hooks on and a $10 ceiling. Missing rubric, leak-free split, pinned confined runner, paid-run authorization, baseline, held-out score, reviewed diff and go/no-go. Keep as discovery; no nightly training.

**sk-jy8 — close: “This week projection parked; don't add three summary writes for an inactive consumer.”** `rg -n 'Summary' docs/specs/this-week.md` in utils/foreman confirms decision 12 and projection format; `rg '^status:' tickets/fm-49x.3.md` shows open. `rg '## Summary' skills/{dispatch,foreman}/SKILL.md` in skills finds neither instruction. Foreman skill line 91 bars service use; 21ada29 retired the board transport. Not implemented, no parser proof, and no replacement requirement established.

**sk-l6u.** See build 2. `rg '^###' reports/2026-10-29.md` lists all five merged skills plus a separate adopt entry for correct. The local cursor-plugins clone resolves both endpoints (`git diff --shortstat 850d7f2..4dd1d05 -- pstack/skills`: 454 files). Scope the review to the five mappings, not all upstream changes.

**sk-os0.** `skills/grilling/SKILL.md:10` batches independent questions; `skills/tight-spec/SKILL.md:49` explicitly asks one at a time. 5db2b62, 21ada29 and 48f779e removed the board path. A single card isn't a valid current target. Decide whether a question round should still be batched outside live chat; don't silently change interactive interviews.

**sk-osk — close: “Pin advanced beyond c742dd6; remaining merged-source review consolidated in sk-l6u.”** `rg -n 'sources.pstack|4dd1d05|statechart|formal-verification|ketchup-video' catalog.toml` shows one pstack source at 4dd1d05, statechart on it, both formal skills mapped and ketchup-video explicitly dropped (lines 321–323). `git log --oneline --grep=pstack` shows c83c9d6 and 9b57cdc. `foreman ls --json` shows the Oct 30 scope reduction. No second pin bump.

**sk-qvy.** See build 1. `skills/devserve/scripts/test_integration.py:85–86` (573bdc1) returns all previews; `test_tmux_integration.py:16` (98e5eb5) shares it. Calling `IntegrationTest.rows()` with a fake CLI returning apps `else` and `stub` returned both for `self.app='stub'`. sk-99j records three failures unfiltered and 41/41 filtered. No live service test run here.

## Ordered unattended builds

1. **sk-qvy · devserve test isolation.** Filter the shared `rows()` helper by exact `self.app`. Add a mixed-list regression with a foreign row first; verify both backends, empty results, count, ports, cleanup and foreign preview survival. Run `DEVSERVE_INTEGRATION=1` only in a disposable user/service and Postgres environment with a second synthetic preview. Tests call global `gc` and `down`; filtering assertions alone doesn't make a shared machine safe. Without isolation, stop after fixture tests and leave live acceptance open.
2. **sk-l6u · independent, report only.** Compare the pinned source hunks in `~/dev/utils/skill-sources/cursor-plugins` against the catalog mappings and current tight-spec, principles, diagnosing-bugs, implement and tdd. Deliver five port/skip recommendations with source path, commit, house rule affected and verification example. Check all five against the digest and later house history. No fetch, pin change or edits to skills; avoid undoing newer house decisions. Can run alongside 1.
3. **sk-7on · devserve cleanup, after 1 and the dispatch cutover.** Use `skills/dispatch/scripts/{preview-cleanup.py,test_preview_cleanup.py}` and inspect devserve registry reads during async removal. Reproduce a transient re-list failure with a controlled fixture first; expose sanitized stderr, retry only a proven transient read with a bound, never repeat a drop. Test persistent failure, wrong owner, malformed output and retained terminal. Verify one invocation against a disposable DB preview and confirm actual DB removal. If no race reproduces, report diagnostics only; don't claim the original bug fixed. `feat/docket-cutover` also touches both dispatch files.

## Decisions for Ryan

Each **yes** accepts the recommendation.

- **sk-9rl:** Keep protected agent commits blocked outright and require you to review and commit protected changes yourself outside the agent path, with no agent-settable override? Require both hook paths to demonstrate that boundary before relying on it.
- **dot-oqs:** Take only Ghostty tmux features beyond #21, keeping current Ghostty bindings, WezTerm on other platforms and current git aliases?
- **dot-ie2:** Keep one coordinator and one space per build until simultaneous initiatives actually need separate routing?
- **sk-3iq / sk-clh:** Retire the missing local-tooling requests here, without changing any separate work checkout, and reconsider only if you identify a surviving source to preserve?
- **sk-os0:** Keep live tight-spec interviews one question at a time, but batch independent asynchronous questions in one numbered message using grilling's format?
- **sk-eqk:** Add a manual report-only prompt to weekly upkeep instead of scheduling transcript collection? Choose a private destination at run time and notify in that session.
- **sk-0ec / sk-i4k:** Park consolidation until the original offline rule list is available, and keep SkillOpt unfunded until a fixture and scorer spec is reviewable?
- **Live checks:** Schedule the Herdr swap separately from the platform smoke tests. Use the next eligible app session for devserve. Review backup policy and disc identification in a private session; no general approval here authorizes a move, overwrite or deletion.
