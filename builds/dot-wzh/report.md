# dot-wzh report: Pi loads only house-guard

Status: **complete**. Branch `feat/dot-wzh-pi-packages`, passing HEAD `5d0a26ed39105913bdc33c31ea72d7784293d70d`. Nothing pushed.

## What changed

- `agents/pi/settings.json` gains three keys that `task pi:settings` owns outright:
  - `"packages": ["../../dev/utils/skills/pi/house-guard"]` (same relative path as today; pi-subagents, pi-jev, pi-jev-eye, pi-jev-compaction, pi-jev-lens and pi-jev-route are gone from what Pi loads).
  - `"defaultTools": ["read", "bash", "edit", "write", "grep", "find", "ls"]`: Pi's four documented defaults (`docs/settings.md`, Tools) plus the three that pi-jev-lens used to supply. A plain list, so `--check` compares exact values.
  - `"skills": ["!skills/omarchy*", "!skills/superwhisper"]`, per owner answer dot-q-b0f49bb6f5746b9c (A): hidden in every Pi session. The symlinks in `~/.pi/agent/skills` stay. The pattern form is `!pattern` glob exclusion, resolved from the agent dir (`docs/settings.md`, Resources).
- `scripts/pi-settings.py`: no change to merge logic (owned keys were already replaced by value). `--check`, which `task doctor` runs, now prints a **note** naming packages in `~/.pi/agent/npm/package.json` dependencies that the tracked list doesn't load. It never fails on that and never uninstalls. An unreadable manifest is also only a note.
- `scripts/test_pi_settings.py`: 7 new tests; 3 existing ones reworked because they treated `packages` as unowned.
- `AGENTS.md`: the Pi settings sentence now says each list is owned outright and that doctor notes unloaded npm installs.
- Doctor: `Taskfile.dist.yml`'s doctor already calls `pi-settings.py --check`; no taskfile change needed.
- Omarchy skills lever is the settings key, so no change in skills' dispatch launcher is needed.

Commits: `bc78421` (packages, defaultTools, npm note, tests), `73bd135` (skills exclusion), `5d0a26e` (AGENTS.md wording).

## Evidence

All under `~/dev/dotfiles/builds/dot-wzh/evidence/`.

### TDD (seams at the command line, scratch `HOME`)

- Red, before the fragment changed (`red.txt`): 4 of the new tests failed: seven packages → house-guard only + search tools, extra package reported, missing tool reported, npm note.
- Red for the skills key (`red-skills.txt`): `test_omarchy_and_superwhisper_skills_are_excluded` failed.
- Green: 16 tests OK.
- Seam 3 (keys the fragment doesn't own stay): `test_sets_owned_keys_and_keeps_everything_else_by_value`, `test_todays_seven_packages_become_house_guard_only_with_search_tools` (checks `extensions`, `enabledModels`, changelog state survive), `test_check_ignores_unowned_keys_and_pi_state`.

### End to end, scratch `HOME` copy of the real setup (live `~/.pi` never written)

Scratch home: a copy of `~/.pi/agent` (settings, npm installs, extensions and skills links, auth, themes) with `dev/utils/skills`, `.agents` and `.config/omarchy` linked so relative paths resolve the same as live. Two start styles:
- interactive: `env PI_JEV_AUTO=1 JEV_LENS_LOG=0 pi --no-session` (what the zsh `pi()` function exports, then the binary);
- dispatch: `env DEVSERVE_OWNER=… pi --model anthropic/claude-opus-5-5 --no-session`, with a probe extension (`-e`) that wrote `pi.getActiveTools()` at `session_start`.

Neither session was ever sent a prompt.

Before (`before-interactive.txt`, `before-dispatch.txt`; both identical apart from the model):

```
[Extension issues]
  ~/.pi/agent/npm/node_modules/pi-subagents/package.json
    Host-provided extension packages must be declared in peerDependencies with a "*" range, not dependencies: typebox. ...
 Warning: pi-jev-compaction: TYPESAFE_API_KEY is missing. 1) Get a personal key at ...
 Warning: jev-lens: no TypeSafe API key. Run /jev-lens key (or set TYPESAFE_API_KEY). Using the mock classifier until then.
 Warning: Extension package ".../pi-subagents/package.json": Host-provided extension packages must be declared in peerDependencies ...
...
jev: unconfigured jev-lens(mock) (presend −0.0k · 0/0 · 0 recalls) Eye: ● ON (Jev)
```

Applying (`apply.txt`, script run with `HOME=<scratch>`):

```
$ --check   -> note: installed in <scratch>/.pi/agent/npm but not loaded: @bismawy/pi-jev-eye, @each1024/pi-jev-route, pi-jev, pi-jev-compaction, pi-jev-lens, pi-subagents, pi-web-search (prune with npm uninstall there)
              <scratch>/.pi/agent/settings.json: packages, defaultTools out of date; run task pi:settings   (rc=1)
$ apply     -> Pi settings: updated packages, defaultTools
$ --check   -> same note, then "Pi settings: current" (rc=0)
$ apply     -> Pi settings: updated skills        (after the skills commit)
```

After, final fragment (`final-interactive.txt`, `final-dispatch.txt`): the whole screen is the editor frame and the model line. No `[Extension issues]`, no `Warning:`, no jev footer.

```
──────── ~/dev/dotfiles-pi-packages (feat/dot-wzh-pi-packages) ─
────────
                                   (anthropic) claude-opus-5-5 • medium
```

Tools (`before-tools.json` → `final-tools.json`):
- before, active: read, bash, edit, write, web_fetch, web_search, subagent, bg_wait, recall, grep, find, ls, jev_find_tools, jev_find_skill, jev_evaluate, jev_route_history, jev_supervision_status
- after, active: `read, bash, edit, write, grep, find, ls, web_fetch, web_search`

`--verbose` start (`after-verbose.txt` before the skills key, `final-verbose.txt` after):
- Extensions: Omarchy's four (web-fetch, web-search, backdrop, footer) plus `~/dev/utils/skills/pi/house-guard`. house-guard loads.
- Skills: 76 → 68 lines. All 7 `~/.pi/agent/skills/omarchy*` and `superwhisper` are gone; all `~/.agents/skills/*` still load.

### Gate

`nice -n 19 task --concurrency 4 ci:run` at `5d0a26e` → `✅ All CI checks passed` (`gate-ci-run.txt`). The commit-msg hook also ran it green for each commit.

Recorded: `(cd ~/dev/dotfiles && python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate dot-wzh --gate 'nice -n 19 task --concurrency 4 ci:run')` → `check_gate dot-wzh: ok`, `gates feat/dot-wzh-pi-packages: ok`. The first try was refused with "main checkout lock busy"; the retry 30 s later passed.

`git status --short` is clean.

## Review (against a014414, in-session)

### Standards
- Minor, fixed (`5d0a26e`): AGENTS.md said only `packages` was owned outright; `skills` and `defaultTools` are too.
- Minor, open: `unloaded_npm` assumes `dependencies` is an object. A malformed type yields an odd note rather than an error. Harmless: npm writes that file.
- Otherwise it fits the file: small functions, no new abstraction, stdlib only, no absolute home paths or user names in tracked files.

### Spec (dot-wzh notes and sk-52z.6)
- Six packages removed, house-guard kept with the same relative path: done.
- grep, find and ls via `defaultTools`: done.
- Omarchy skills (and superwhisper, owner answer A) out of builds via a settings key: done, in all sessions.
- No "Extension issues" or "Warning:" on interactive-style or dispatch-style starts: shown in the scratch home.
- `task pi:settings` applies it on install and sync (already wired), and `task doctor` reports drift: done. It notes unloaded npm installs without failing, and nothing is uninstalled.
- No scope creep.

### Risk (shared config)
- Owning `packages` and `skills` outright means anything added later by `pi install` or a hand-added skill path is reverted by the next `task sync`, and doctor fails until then. Owner's decision for `packages`; it follows from answer A for `skills`. Today's live file has no `skills` key, so nothing is lost now.
- Until the owner runs `task pi:settings` (or sync), the live machine is unchanged. `--check` against the live home (read-only) currently reports `packages, defaultTools out of date` (skills as well after `73bd135`).
- Safe because the merge path is unchanged and still tested: atomic replace, 0600 permissions, no rewrite when current, refusal of invalid JSON and symlinks.
- Stale `extensionChangelogVersions` entries for removed packages stay; Pi ignores them.

## Remaining work / discovered (for the coordinator to file)

1. **The owner's zsh `pi()` function in `~/.zshrc.local` is now dead weight.** It exports `PI_JEV_AUTO=1` and `JEV_LENS_LOG=0` and reads a TypeSafe key from 1Password on every interactive start. With the jev packages gone it does nothing useful. If 1Password is locked it still prints `pi: could not read the Jev API key…` to stderr. Owner's untracked file; not touched.
2. Prune `~/.pi/agent/npm` (the 7 packages, including the stray `pi-web-search`). This is owner work; doctor now lists them. `~/.pi/agent/jev-route.sqlite` (about 30 MB) and `~/.pi/agent/pi-jev-eye/` are leftovers too.
3. Tell skills t2j7 at merge so sk-52z.6 can run its end-state check (from the dot-wzh notes).

## Deviations and housekeeping

- **Test sessions:** I didn't use the brief's authorized command (`--tools read --no-skills --no-context-files`), because it would have overridden `defaultTools` and skills, which are what this checks. All were started with `hc run --bg --label ticket=dot-wzh --label scratch=1`, never given a prompt, at most three at a time, and stopped with `hc kill`: t2zh, t2zj, t2zk, t2zm, t2zn, t2zv, t2zw, t2zx.
- **Stray file:** this build session (still on the old packages) kept writing `.pi/jev-lens.log` into the worktree. I deleted it at the end. It may reappear while this session runs; it isn't from the gates.
- **Scratch cleanup:** the scratch home in `/tmp` (which held a copy of `auth.json`), the probe and the launch scripts are deleted.
