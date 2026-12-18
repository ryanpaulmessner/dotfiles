# dot-j7b report: upstream sync through 5203a03, launchd recheck watcher on macOS

Status: complete. Nothing enabled, loaded or written to `~/Library/LaunchAgents`.

## What changed

Commits on `chore/dot-j7b-upstream-recheck` (no push, PR or merge):

- `5130bf4` `chore(dot-j7b): merge upstream through 5203a03`. Normal merge commit. Upstream history kept.
- `05010ce` `fix(services): keep version-manager shims behind cargo and ~/.local on the agent PATH (dot-j7b)`.
  Files: `services/dispatch-recheck/service.sh`, `services/dispatch-recheck/test_service.py`.

`git merge-base --is-ancestor d88640e HEAD` and `... 5203a03 HEAD` both succeed. `git log HEAD..upstream/master` is empty.

### Upstream commits left out

None. Every upstream commit through 5203a03 is merged, including `d88640e` (PR 107, 108, 106 content) and `73ed8b3` (dot-fhe stop timeout).

### Conflicts and resolutions

| File | Upstream change | Fork change | Resolution |
| --- | --- | --- | --- |
| `AGENTS.md` (Checks) | `ci:run` now also covers the recheck service tests. | Fork's `ci:run`, `ci:push`, `ci:editorconfig:lint` and `ci:hooks` wording. | Kept the fork's bullets. Added "recheck service tests" to the `ci:run` bullet. |
| `taskfiles/ci.yml` | Added `dispatch-recheck:test` task and ran it in `run` deps. | Fork's `python:check`, `push`, `run → commit` layout, GIT-var stripping in `hooks`. | Kept the fork's structure. Added upstream's `dispatch-recheck:test` task after `backup:test`, and added it to `commit` deps (the fork's equivalent of upstream's `run` deps). |

No other conflicts. `agents/claude-hooks` changes came through the merge unedited. `tickets/` and `builds/` files came through the merge unedited.

Merge-base note: `git merge-base HEAD upstream/master` is `84ac2d8`, not `210b747`. My first overlap check used the wrong base and was discarded; the conflicts above come from the real merge.

## Done-when evidence

- Ancestry: `d88640e` and `5203a03` are ancestors of HEAD.
- Each Mac fix has a test that failed first (see "Mac fix" below). Both new PATH tests failed on the merge commit before the fix (`AssertionError: ... unexpectedly found`, `4 not less than 3`) and pass after.
- `services/dispatch-recheck` tests under Homebrew `python3.14` (3.14.6): 25 run, OK, 7 skipped (systemd-only on Omarchy). Same result with `/bin/bash` 3.2 first on PATH (`PATH=/bin:/opt/homebrew/bin:...`).
- Rendered plist `plutil -lint`: `OK` (both bashes).
- Gates, with `/opt/homebrew/bin` first on PATH:
  - `task ci:hooks`: 224 tests, OK.
  - `task -C 4 ci:run`: `✅ All CI checks passed`.
  - `task ci:fmt:check`: exit 0.
  - `git diff --check HEAD~2 HEAD`: exit 0.
- Flake: the first commit attempt (merge commit hook running `ci:run`) failed one test in `test_recorded_asks` (a stop-hook assertion expected empty stdout and got a block decision; the test name was not captured in the hook log). Rerun of that file alone: 17/17 OK. Second commit attempt with the same `ci:run`: 44/44 OK, commit created. Re-run of `ci:hooks` and `ci:run` later: OK.

## Mac checks (read-only)

Method: `service.sh install` run in a scratch HOME (`/tmp/dotj7b-render.*`) with a logging `launchctl` stub that never touches launchd. The real `~/Library/LaunchAgents/dotfiles.dispatch-recheck.plist` is absent and was not created. `doctor` was run for real under both bashes and reports "not installed" (correct, nothing enabled).

Rendered agent, `$HOME` substituted for the scratch home:

- PATH: `$HOME/.cargo/bin:$HOME/.local/bin:/opt/homebrew/bin:/usr/local/bin:$HOME/.asdf/shims:/usr/bin:/bin:/usr/sbin:/sbin`
  - `docket` resolves to `$HOME/.cargo/bin/docket` and `hc` to `$HOME/.local/bin/hc`. No shim directory precedes either.
- Interpreter: `/opt/homebrew/bin/python3.14`.
- `plutil -lint`: OK. File mode 644.
- Calls made to the stub: `print`, `enable`, `bootstrap gui/<uid> <plist>`. No `bootout` (nothing was loaded in the scratch run).

Same PATH result under `/bin/bash` 3.2.57 and `/opt/homebrew/bin/bash` 5.3.15.

Shim probe (the case that matters, `agent_path` called directly, `$HOME` substituted):

- Pre-fix script (`5130bf4`), docket only in a `.../shims` directory placed first on PATH:
  `/tmp/.../shims:$HOME/.local/bin:/opt/homebrew/bin:...` (shim first, the PR 108 failure).
- Fixed script (`05010ce`), same probe:
  `$HOME/.local/bin:$HOME/.cargo/bin:/opt/homebrew/bin:/usr/local/bin:$HOME/.asdf/shims:...`
  (shim directory dropped from the derived list, and still present after cargo and `~/.local`).

Other macOS checks, no change needed:

- `launchctl list <label>` output (read-only query of an Apple label): `"PID" = 711;` on a running job; a missing label exits 113. Both match `doctor_launchd`'s `grep` and error handling.
- `launchctl print` for an unloaded label exits non-zero, so the bootout branch is skipped correctly.
- bash 3.2: the script runs; `local dirs=()` is never empty under `set -u`, so the 3.2 empty-array trap does not fire.
- `shellcheck services/dispatch-recheck/service.sh`: clean. `shfmt -d` shows a diff that upstream's unmodified script also has (pre-existing, not gated).

## Upstream notes

These are for the desktop coordinator to forward. Nothing was sent upstream directly.

1. **File:** `services/dispatch-recheck/service.sh`, function `agent_path`.
   **Cause:** `agent_path` used the directory of whatever `command -v docket` and `command -v hc` returned. If that was a version-manager shim directory (`.../shims`, asdf or mise), the shim directory went first on the agent PATH. Separately, the fixed list put `$HOME/.asdf/shims` before `$HOME/.cargo/bin`, so with docket missing from the install-time PATH the shim directory still came ahead of cargo.
   **Fix:** skip any `command -v` result whose path contains `/shims/`, and list `$HOME/.cargo/bin` and `$HOME/.local/bin` before Homebrew and the shim directory. Shim directories stay on the PATH, just after cargo and `~/.local`, so a shim-only docket still resolves.
   **Tests:** `test_docket_from_a_version_manager_shim_is_not_used` and `test_cargo_and_local_bin_precede_version_manager_shims` in `LaunchdTest`. Both failed before the fix.
2. **File:** `services/dispatch-recheck/test_service.py`, `LaunchdTest`. No code change: added `test_plutil_rejection_stops_before_bootstrap`. Upstream's fixture PATH does not include `plutil`, so the lint branch of `install_launchd` was never exercised. The new test stubs `plutil` to fail and asserts no `bootstrap` call. This is a regression guard, not a failed-first test.
3. **Verified, no change:** `launchctl list` parsing (against real macOS output), `bootstrap` and `bootout` ordering, bash 3.2 execution, and `plutil -lint` on the rendered plist.

## Review notes

Run in this session, one axis at a time, no subagents. Scope: the merge's changes to `services/`, `taskfiles/`, `Taskfile.dist.yml`, `README.md`, `AGENTS.md`, plus the fix commit. `agents/claude-hooks` was not edited.

### Standards

- No documented-standard breach. `AGENTS.md` describes `ci:run` accurately after the resolution. Tracked files contain no machine paths, user names or host names. The only match for `/Users/` is the existing privacy test's needle list.
- Important: none. Minor: none.
- Declined to judge: the shfmt diff on `service.sh` (pre-existing in upstream, not a repo gate; the repo formatter is dprint).
- Verdict: Ready.

### Spec

- Merge through at least `d88640e`: met (through `5203a03`).
- Mac fixes in this fork where launchd needs them: PATH ordering (fixed); `launchctl` parsing, bootstrap/bootout, plutil and bash 3.2 checked, no change needed.
- Render checks: PATH finds cargo's `docket` and `~/.local/bin/hc` with no shim ahead; interpreter is `/opt/homebrew/bin/python3.14`. Met.
- Not enabled or loaded, no write to `~/Library/LaunchAgents`: met.
- Open: `dot:dispatch-recheck-enable` not run for real. The brief's "after merge and confirmation" step is an owner step.
- Verdict: Ready.

### Risk

- What the change does: the launchd agent's PATH is now built from non-shim tool directories, then `~/.cargo/bin` and `~/.local/bin`, then Homebrew and system paths, with the shim directory after them. It changes only the launchd branch. The systemd unit is untouched.
- Safety fact: the rendered PATH never has a shim directory ahead of cargo or `~/.local/bin`. Proven by the render output and the shim probe above.
- Confirmed risks:
  - Bootstrap failing after a successful bootout leaves the agent unloaded. Pre-existing, unchanged. `doctor` reports "not loaded". Likelihood low. Check: `task doctor` after enabling.
  - Enabling needs a GUI login session. Over SSH, `bootstrap gui/<uid>` will fail. Owner step.
- Cleared: no persistence or wire-format change beyond the plist the agent already wrote; no concurrency change; no public API change.
- Cheapest pre-merge check: already run (render plus probe).
- Verdict: Ready with the owner enable step.

## Remaining work and gaps

1. Owner step, after the skills coordinator confirms `recheck.py` is installed: `task dot:dispatch-recheck-enable` from a logged-in desktop terminal, then `launchctl list dotfiles.dispatch-recheck` (PID), `~/Library/Logs/dispatch-recheck.log` (no errors), `~/.local/state/dispatch/recheck/*.lock`, and `task doctor`. Not run here.
2. `task ci:push` does not run `dispatch-recheck:test`. Upstream placed it in `ci:run` only, and I kept that placement. Say if you want it in `push` too.
3. The plist renders the `command -v` PATH entries before the fixed list. A user whose `docket` is only in a shim directory still gets the shim, now after cargo and `~/.local/bin`. Not tested against a real asdf reshim.

## Try it

None. No user-facing change; no browser checks.

## Gate output

- `task ci:hooks`: `Ran 224 tests ... OK` (exit 0).
- `task -C 4 ci:run`: `✅ All CI checks passed` (exit 0).
- `task ci:fmt:check`: `dprint check` (exit 0).
- `git diff --check HEAD~2 HEAD`: exit 0.
- `services/dispatch-recheck` tests under `python3.14`: 25 run, OK, 7 skipped; same under `/bin/bash` 3.2.

Scratch files are under `/tmp/dotj7b-*` (renders, probes). Not in the repo, not deleted (a guard refused an `rm -rf`).

## Round r1

Review finding: `taskfiles/ci.yml` listed `dispatch-recheck:test` twice in the `commit` deps (a leftover from my merge resolution), so the service tests ran twice. Fixed by removing the second entry; the first entry remains.

- Commit: `cafd8ef` `fix(ci): run the recheck service tests once (dot-j7b)`. One file, 3 deletions. Commit hook `ci:run` passed.
- Gate: `task -C 4 ci:run` with `/opt/homebrew/bin` first on PATH: exit 0, `✅ All CI checks passed`.
- Check: `grep -c 'task: dispatch-recheck:test' taskfiles/ci.yml` returns 1.
