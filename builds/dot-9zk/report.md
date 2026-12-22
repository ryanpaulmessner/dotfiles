# dot-9zk report: Pi harness settings via `task pi:settings`

Status: complete. Not user-facing (the brief's Design section is "None"), so no Try it block.

## Summary

- `config/pi/settings.json` holds the five owned keys with today's values: `defaultModel`, `defaultProvider`, `theme`, `quietStartup`, `collapseChangelog`.
- `scripts/pi-settings.py` merges them into `~/.pi/agent/settings.json`. It owns only the fragment's keys and keeps every other key by value (`packages`, `lastChangelogVersion`, `extensionChangelogVersions`, unknown keys).
- `task pi:settings` is added to `dot:install` and `dot:sync` after `:claude:hooks`. `task doctor` has a "Pi settings" section that runs `--check`.
- The test `scripts/test_pi_settings.py` runs in `ci:run` as `pi-settings:test`.
- AGENTS.md and README.md each got one line.
- No untracked local override file. No machine-specific value is known yet.

## Commits

- `6b554d1` test(dot-9zk): cover Pi settings merge seams (fragment + tests)
- `9305d2e` feat(dot-9zk): merge Pi harness settings with task pi:settings (script, tasks, doctor, CI, docs)

Branch `feat/dot-9zk-pi-settings`, HEAD `9305d2e84dc70df08a42437dc550fc90fb620885`. Not pushed.

## Evidence

- **Red first:** the tests were written and run with the fragment present but `scripts/pi-settings.py` absent. All 9 tests failed (`can't open file ... pi-settings.py`). Caveat: these failures were "missing script", not behavioral assertion failures, so the red phase did not prove each seam's assertion in isolation. Each seam's assertion was then satisfied by the green implementation.
- **Green:** `python3 -B scripts/test_pi_settings.py` → 9 tests OK.
- **Seams covered:**
  1. Missing file → created with only owned keys, mode 0600.
  2. Existing file with `packages`, changelog state and an unknown key → owned keys set, others equal by value, mode 0600.
  3. Matching values → file not rewritten (mtime and bytes unchanged, output `current`).
  4. Invalid JSON, `[]` and `"text"` → refused with the path in stderr, file bytes unchanged.
  5. Doctor `--check`: matching passes; changed `theme` fails naming `theme`; missing key fails naming it; changes to `packages` and state pass.
  - Extra: `~/.pi/agent` absent → one skip line, no `~/.pi` created.
- **Dry run against a copy of today's live file** (temp HOME, the live file only read): `Pi settings: current`, `--check` rc 0, no key changed, mode 0600. The live file's mtime was not touched. `task pi:settings` was not run against the real HOME.
- **Drift case in temp HOME:** `theme` changed to `dark` → `--check` rc 1, stderr `theme out of date; run task pi:settings`. Changing only `packages` and `lastChangelogVersion` → rc 0.
- **Gates at HEAD 9305d2e:**
  1. `nice -n 19 task --concurrency 4 ci:run` → `✅ All CI checks passed`, rc 0.
  2. `nice -n 19 task --concurrency 4 ci:fmt:check` → `dprint check`, rc 0.
- `git status --short` shows only `?? .pi/`. That directory was already there at the start (Pi's jev-eye log), is not part of this build, and was not committed.
- **Closeout gate record:** `closeout.py gate dot-9zk` → `check_gate dot-9zk: ok`, `gates feat/dot-9zk-pi-settings: ok`. Commands recorded: `nice -n 19 task --concurrency 4 ci:run`, `nice -n 19 task --concurrency 4 ci:fmt:check`.

## Review (code-review on 5d951ed..9305d2e)

- **Standards:** no open findings. The script follows `claude-hooks.py` (unique-key JSON, symlink refusal, `ValueError` → one-line stderr). Comparison uses canonical JSON, so `1` never matches `true`.
- **Spec:** all five seams plus the skip case are covered by tests that were run. No open findings.
- **Risk:**
  - Persistence: write is `mkstemp` in `~/.pi/agent`, fsync, chmod 0600, `os.replace`. The temp file is removed on failure.
  - Wire format: values are preserved; the file is re-indented to two spaces when a write happens. Pi reads the same JSON.
  - Concurrency (open, accepted): the merge is read-then-replace. If Pi writes `settings.json` between the read and the replace, Pi's change is lost. The window is milliseconds and only runs during install, sync or a manual `task pi:settings`. Not fixed.
- No Critical or Important findings; no fixes were needed after review.

## Remaining work / residual risks

- Open risk above: a Pi-side settings write racing `task pi:settings`.
- No `~/.pi/agent/settings.local` style override exists. Add one if a machine-specific value appears.
- `task doctor` was not run end to end (it does network ssh checks). Its Pi section was exercised with `python3 -B scripts/pi-settings.py --check` in a temp HOME.
- Discovered work for the coordinator to file (not created here): none beyond the risk above.

No child sessions were started, so there are no `hc kill` addresses to list.
