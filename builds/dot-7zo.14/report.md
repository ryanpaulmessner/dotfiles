# dot-7zo.14 report

## Changed

Committed `3ef176166e6a9d15c32c93545aba85435713f670` on `feat/dot-7zo.14-herdr-package`.
Only `taskfiles/pacman.yml` changed. Its Omarchy sync task installs `herdr-app herdr-core` when `herdr-app` is absent from PATH; otherwise it skips both packages. No curl installer, service operations, other platform changes, pushes, or ticket edits.

## Acceptance evidence

1. **Omarchy-only package list:** `rg -n 'herdr-app|herdr-core' taskfiles Brewfile installer` returned only `taskfiles/pacman.yml`. The existing Linux platform constraint and `/usr/share/omarchy` status guard are unchanged.
2. **Live package task leaves Herdr alone:** `task pacman:sync` exited 0 and printed `Herdr is already available; leaving it untouched`. Before and after:
   - `herdr-app --version`: `herdr-app 0.1.21`.
   - core serve PID `62445`, start `Sat Dec 12 14:15:10 2026`.
   - core hold PID `62904`, start `Sat Dec 12 14:16:12 2026`.
   - core connect PID `176703`, start `Sat Dec 12 19:13:52 2026`.
   A final post-commit observation returned those same values.
3. **CI:** `task ci:run` passed in t16, in the commit hook, and again post-commit in t17. Both terminal runs exited 0; final output below.

Before executing the live package task, read `/usr/sbin/omarchy-pkg-add` and `/usr/sbin/omarchy-pkg-missing`, checked the task dry run, confirmed package queue/defer environment variables were unset, and queried all nine existing baseline packages with `pacman -Q`. All were installed. The package helper exits before sudo/pacman installation when every requested package exists; the new guard skips both Herdr packages. Therefore this run required no sudo and installed/upgraded nothing.

Read-only `pacman -Si herdr-app herdr-core` reports both in repository `omarchy`, packaged by Omarchy: `herdr-app 0.1.20-1`, `herdr-core 0.1.23-1`. These are configured Omarchy binary repository packages, not AUR packages or Arch's official core/extra repositories.

Additional isolated check: parsed the actual task YAML with Python/PyYAML and executed its Herdr command using `/bin/sh` with a temporary PATH containing an `omarchy` recording stub. Without an app, the exact call was `pkg add herdr-app herdr-core`; with an executable app present, neither installer nor app was invoked. Both assertions passed. No real package installation occurred in that check.

## Review

Fixed point: `8a61801950d335aaad61492d61a5c1066df34169`; reviewed the nonempty three-dot diff and its single commit. Axes performed sequentially in this session, without subagents.

### Standards

Ready. No Critical, Important, or Minor findings; none fixed or open. Checked repository instructions and house baseline. Change is a small package-task conditional, not a new stateful lifecycle or abstraction. Existing platform scoping remains intact; the comment documents the external-install preservation constraint. Tool-enforced formatting checks passed.

Declined to judge: unrelated existing package-management behavior and other workstreams, outside this diff.

### Spec

Ready. No Critical, Important, or Minor findings; none fixed or open. Decision 7 and all three ticket acceptance lines are satisfied by the scoped diff and verification above. No unrequested platform/config/service changes.

Declined to judge: actual installation on a fresh machine, because this machine's existing installation must not be replaced. The absent-app branch was exercised with a recording stub instead; package availability was checked read-only.

## Final gate output

Post-commit `task ci:run`, terminal t17, exit 0:

```text
✅ All CI checks passed
```

`git diff --check 8a61801950d335aaad61492d61a5c1066df34169...HEAD` exited 0.
Commit hooks passed: secret scan, formatting, foreman check, conventional commit validation, and CI.

## Remaining / not verified

No remaining ticket acceptance work. Fresh-machine download/install was not performed, as noted above. Existing untracked `.pi/` was present at session start and left untouched. No tracked uncommitted changes remain. Test terminals t16 and t17 have exited and were not removed (coordinator owns terminal removal).
