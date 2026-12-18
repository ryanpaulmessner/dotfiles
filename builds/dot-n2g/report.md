# Report: dot-n2g

Status: complete. Branch `feat/dot-n2g-recheck-service` in `~/dev/dotfiles-recheck`, not pushed.
The live service was never installed, enabled or started.

## What changed

- `services/dispatch-recheck/` (new folder). I put it under `services/` and not next to `backup/` because it isn't
  part of the backup job and runs on both platforms; `backup/` is an Omarchy-only feature with its own README.
  - `dispatch-recheck.service`: the decided systemd unit (`ConditionPathIsDirectory=/usr/share/omarchy`,
    `Type=simple`, the exact `ExecStart`, `Restart=on-failure`, `WantedBy=default.target`).
  - `dispatch-recheck.plist`: a launchd agent template, label `dotfiles.dispatch-recheck`, with the same arguments,
    `KeepAlive`, `RunAtLoad` and a log at `~/Library/Logs/dispatch-recheck.log`. Placeholders `@PYTHON@`,
    `@HOME@` and `@PATH@` keep home paths out of the tracked file. The template is itself a valid plist.
  - `service.sh install|doctor`: picks launchd when `uname -s` is Darwin, systemd when `/usr/share/omarchy`
    exists, and refuses anything else.
    - install refuses with `Refusing: ~/.agents/skills/dispatch/scripts/recheck.py is missing. Install the skills
      repo's dispatch skill first...` before touching anything.
    - systemd: `install -Dm644` into `${XDG_CONFIG_HOME:-~/.config}/systemd/user`, then `daemon-reload`, `enable`,
      `restart` (restart, not `enable --now`, so reruns pick up a changed unit or script).
    - launchd: resolves Python with `hook-python.sh --resolve` (python3.14 first, so Homebrew's) and makes it
      absolute. It renders the plist with plistlib into `~/Library/LaunchAgents/dotfiles.dispatch-recheck.plist`
      (0644) and runs `plutil -lint` when present. If the agent is loaded it runs `bootout` and waits until
      `launchctl print` loses it, then runs `launchctl enable` and `launchctl bootstrap gui/<uid>`. PATH is the
      install-time dirs of `docket` and `hc`, then `/opt/homebrew/bin`, `/usr/local/bin`, `~/.local/bin`,
      asdf shims, `~/.cargo/bin` and system dirs.
    - doctor: not installed → `⚠️` and exit 0 (doctor still passes before you opt in); installed but not active or
      not enabled (systemd), or not loaded or no PID (launchd) → `❌` and exit 1; running → `✅`.
  - `test_service.py`: 20 tests across all four seams.
- `taskfiles/dotfiles.yml`: `dot:dispatch-recheck-enable` next to `backup-enable`. It is not in `install` or `sync`.
- `Taskfile.dist.yml`: a "Dispatch Recheck Service" section in `task doctor` that counts a failure.
- `taskfiles/ci.yml`: `ci:dispatch-recheck:test`, added to `ci:run` deps.
- `README.md` paragraph and two `AGENTS.md` Checks lines.

Commits: `9fb397e` feat(services), `049434a` docs(services). Passing HEAD `049434acd909a192d8b60f2f8ce3c8e0f3104c6a`.

## Evidence

- Red first: before the service files existed, `python3 -B -m unittest discover -s services/dispatch-recheck`
  gave `FAILED (failures=8, errors=9, skipped=1)`. Only the no-home-path test and the "install/sync leave it
  alone" test passed, because both hold vacuously when the files are missing.
- Green: `Ran 20 tests ... OK (skipped=1)` (the skip is `plutil`, macOS only). `systemd-analyze --user verify` on a
  copy of the unit exits 0 with no warnings.
- Tests run the real `task dot:dispatch-recheck-enable` with PATH limited to a scratch `bin/` of symlinked tools
  and stubs for `systemctl`, `launchctl` and `uname`. Scratch `HOME` and `XDG_CONFIG_HOME` mean the real service
  managers can't be reached.
- Real read-only doctor on this machine: `⚠️  dispatch-recheck.service not installed (run 'task
  dot:dispatch-recheck-enable')`, exit 0. Full `task doctor` places it after Git Hooks. Its other red lines are
  existing config-link mismatches, because it was run from this worktree.
- A rendered plist from a scratch HOME with Darwin stubbed had absolute python3.14, recheck.py and log paths and no
  placeholders left.
- `task dot:leaks`: `no leaks found`. `git grep` for `/home/`, `/Users/`, the user name and the host name in the
  touched files found only `rpmessner/dotfiles.git` in README (existing) and the test's needle list.
- shellcheck, dprint, typos and yamllint are clean on the touched files.

## Final gates (from worktree root, HEAD 049434a)

1. `nice -n 19 task --concurrency 4 ci:run` → `✅ All CI checks passed`
2. `nice -n 19 task --concurrency 4 ci:fmt:check` → `dprint check`, exit 0

Recorded:
`(cd "~/dev/dotfiles" && python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate dot-n2g --gate 'nice -n 19 task --concurrency 4 ci:run' --gate 'nice -n 19 task --concurrency 4 ci:fmt:check')`
→ `check_gate dot-n2g: ok`, `gates feat/dot-n2g-recheck-service: ok`.

## Owner commands after merge (sk-z5v already merged)

Omarchy, from `~/dev/dotfiles` after `git pull`:

1. `task dot:dispatch-recheck-enable` → ends with `Enabled dispatch-recheck.service. Check: systemctl --user status
   dispatch-recheck.service`.
2. `systemctl --user status dispatch-recheck.service` → `Active: active (running)`, with
   `/usr/bin/python3 -I .../recheck.py --all --watch --interval 900` in the CGroup.
3. `task doctor` → under 🔁 Dispatch Recheck Service: `✅ dispatch-recheck.service is enabled and running`.
4. Restart check: `systemctl --user kill -s SIGKILL dispatch-recheck.service`, wait a few seconds, then `status`
   shows active again with a new PID. (`Restart=on-failure` restarts after a signal kill, not after a clean exit.)

macOS, from the dotfiles checkout after `git pull` (needs `brew install python@3.14` and the skills repo
installed). Run it from a terminal in the logged-in desktop session, not over SSH: `gui/<uid>` needs it.

1. `task dot:dispatch-recheck-enable` → ends with `Loaded dotfiles.dispatch-recheck. Check: launchctl list
   dotfiles.dispatch-recheck`.
2. `launchctl list | grep dispatch-recheck` → a numeric PID in the first column, not `-`.
3. `task doctor` → `✅ dotfiles.dispatch-recheck is running (PID <n>)`.
4. Restart check: `kill <pid>`, then `launchctl list | grep dispatch-recheck` shows a new PID within about 10 s.
5. Logs: `~/Library/Logs/dispatch-recheck.log`.

## Review (against dfce131)

### Standards

- No Critical or Important findings.
- Minor: `service.sh` switches on `$(platform)` twice, once for `install` and once for `doctor`. These are two
  operations with different branches; I left them as they are.
- Comments added are platform constraints (launchd's minimal PATH, `bootout` being asynchronous, placeholder
  rendering) plus one rationale for `restart`. None narrate.
- State-machine rule: not applicable. Doctor only classifies read-only state and the service has no transitions.

### Spec (dot-n2g)

- Every Touches item is done: unit, launchd agent with Homebrew 3.14 through the `hook-python.sh` lookup and no
  home path, task with a darwin branch that refuses without `recheck.py`, doctor check, README and AGENTS lines.
  Nothing was added to `install` or `sync`.
- A judgment call for you: doctor warns (`⚠️`, not a failure) while the service isn't installed. The ticket says
  "`task doctor` passes on both" after enabling. Failing before you opt in would make doctor red on both machines
  until merge and enable. Once the service is installed, a stopped, failed, disabled or unloaded service fails.
- Unrequested additions: a launchd log file path (otherwise stdout and stderr are lost) and the re-install
  `bootout` handling.

### Risk (shared config: `task doctor`, user service persistence)

- Safety fact: doctor's exit status is unchanged until the owner opts in, because the missing case returns 0.
  Proof level 5: a real read-only `service.sh doctor` on this machine printed the warning with `rc=0`.
- If skills are uninstalled later, systemd gives up after its default start limit (5 fast failures) and doctor
  shows `❌ ... failed`. launchd keeps relaunching on its 10 s throttle and logs each error. Low cost.
- Unverified on a real Mac (none in this session), covered only by stubs and plistlib:
  - `launchctl list <label>` output and the `"PID" = n;` parse
  - `bootstrap`/`bootout`/`enable` behaviour, including the wait loop
  - `plutil -lint` on the rendered and template plists (the template test skips on Linux)
  - whether the rendered PATH finds `docket` and `hc` on the Mac
  - Homebrew python3.14 at `/opt/homebrew/bin`
  - running the task under the Mac's bash 3.2 (the script avoids bash 4 features, but this is untested)
- The no-home-path test's host-name check uses the short host name as a substring. A very generic host name could
  false-fail it. Unlikely, and it's minor.

## Remaining work

- None in this ticket. Enabling on each machine is the owner step above.
- Discovered: none.

## Terminals

None started.
