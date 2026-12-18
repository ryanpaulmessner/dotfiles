## Summary

```text
services/dispatch-recheck/
├── dispatch-recheck.service   # systemd user unit (Omarchy)
├── dispatch-recheck.plist     # launchd agent template (macOS); paths rendered at install
├── service.sh                 # install | doctor, picks systemd or launchd
└── test_service.py            # 20 tests, service managers stubbed

task dot:dispatch-recheck-enable    # you run it; never part of install or sync
task doctor
  🔁 Dispatch Recheck Service
    not installed        → ⚠️  (doctor still passes)
    installed, running   → ✅
    installed, stopped   → ❌ (doctor fails)
```

Tickets: dot-n2g

The dispatch skill's watcher, `recheck.py --all --watch --interval 900` from skills PR 180, runs as a user service. It wakes a repo's coordinator when work it is waiting on clears: a usage limit resets, a hold ends or you answer a question. The install task refuses until the skills repo has put `recheck.py` in place. On macOS the agent gets an explicit PATH that finds `docket` and `hc`, and Homebrew's Python 3.14.

## Try it

On Omarchy, before merge, from the build's worktree (the installed unit is a copy, so it outlives the worktree):

1. `cd ~/dev/dotfiles-recheck && task dot:dispatch-recheck-enable`. It ends with `Enabled dispatch-recheck.service`.
2. `systemctl --user status dispatch-recheck.service` shows `Active: active (running)`, with `recheck.py --all --watch --interval 900` in the CGroup.
3. `task doctor` shows `✅ dispatch-recheck.service is enabled and running` under 🔁 Dispatch Recheck Service.
4. Optional restart check: `systemctl --user kill -s SIGKILL dispatch-recheck.service`, then `status` a few seconds later shows it active with a new PID.

To undo: `systemctl --user disable --now dispatch-recheck.service`, then delete `~/.config/systemd/user/dispatch-recheck.service`.

On the Mac, after merge and `git pull`, from a terminal in the logged-in desktop session (not SSH): run `task dot:dispatch-recheck-enable`, then `launchctl list | grep dispatch-recheck`, which shows a numeric PID. `task doctor` shows `✅ dotfiles.dispatch-recheck is running`. Logs go to `~/Library/Logs/dispatch-recheck.log`.

## Evidence

- **Before:** with the tests but no service files, `python3 -B -m unittest discover -s services/dispatch-recheck` gave `FAILED (failures=8, errors=9, skipped=1)`.
  **After:** `Ran 20 tests ... OK (skipped=1)`. The skip is `plutil -lint`, which only exists on macOS.
- The tests run the real task with `systemctl`, `launchctl` and `uname` stubbed and a scratch `HOME`, so they never reach a real service manager. They cover: the refusal when `recheck.py` is missing; install and enable on each platform; a re-install that unloads the old agent first; doctor's not installed, stopped and running results; and no home path or user name in tracked files.
- `systemd-analyze --user verify` on a copy of the unit: exit 0, no warnings.
- A real read-only `service.sh doctor` on this machine printed `⚠️ dispatch-recheck.service not installed` and exited 0.
- `task dot:leaks`: no leaks found.
- `nice -n 19 task --concurrency 4 ci:run`: `All CI checks passed`. `nice -n 19 task --concurrency 4 ci:fmt:check`: passes.

Not verified on a real Mac (there was none in the build session): the launchctl output parsing, the bootstrap and bootout behaviour, `plutil` on the rendered plist, whether the rendered PATH finds `docket` and `hc`, and running under macOS's bash 3.2. The Mac steps in Try it check all of these.

## Merge Danger

**Door:** two-way

Merging installs nothing. The service exists only after you run the task, and the undo steps in Try it remove it.

**Blast Radius:** doctor

`task doctor` gains a section. It warns, and does not fail, until you install the service. Once installed, a stopped service fails doctor. If the skills repo is later removed, systemd stops retrying after its start limit, while launchd keeps retrying every 10 seconds and logs each failure.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
