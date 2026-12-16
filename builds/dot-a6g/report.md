# dot-a6g — guard tests in CI

Committed `a98ed65777fbe76c072ca3e70c33734856095dc2` on `chore/dot-a6g-ci-hook-tests`. No push, PR, ticket changes or child terminals.

`task ci:hooks` discovers all guard tests with verbose names. GitHub previously only listed Task tasks. The new guard job installs Task, Python 3.14 and the `.tool-versions` shfmt pin, verifies the tools and jq, and runs discovery. The runner exposes versioned Python in `/usr/bin` because the lint approval fixture strips PATH. No hook logic changed. Local shell-dependent suites now name shfmt when skipping. `AGENTS.md` documents the split.

## Decision and timing

Wall clock on this checkout, `nice -n 19 task -C 4 ci:run` unless noted:

| Gate | Seconds | Result |
| --- | ---: | --- |
| Before | 19.518 | Passed, wrote bytecode |
| Full discovery in ci:run with both probes | 72.853 | Both failed as intended |
| Full ci:hooks alone, probes removed | 72.746 | 166 passed |
| Split ci:run before commit | 20.586 | Passed |
| Actual lefthook ci job | 19.00 | Passed |
| Final ci:run after commit | 27.367 | Passed |

Discovery added about 53 seconds, above the 20-second limit. Per brief, `ci:run` still runs the prior seven files in parallel plus registration, backup on Omarchy, and lint. **Use `ci:hooks` for roles, stalled-go and future files**; the final commit gate intentionally does not include them. All Python tasks use `-B` and the CI taskfile sets `PYTHONDONTWRITEBYTECODE=1`.

## Before and after

1. `git status --short --ignored agents scripts backup` was initially empty. After the original successful gate: `?? agents/claude-hooks/__pycache__/` (`test_docket_owner.cpython-314.pyc`). Removed that generated file and directory before retesting. After the commit and after the final gate the same status printed nothing. `git status --short -uall` before and after: only `?? .pi/jev-lens.log`, left untracked as requested.
2. Planted two temporary unittest failures together. Original `ci:run`: `✅ All CI checks passed`, exit 0. With `ci:hooks` wired into `ci:run` before the timing split: `FAIL: test_probe_roles (test_roles.Identity.test_probe_roles)` / `AssertionError: roles probe` and `FAIL: test_probe_stalled (test_stalled_go.StalledGo.test_probe_stalled)` / `AssertionError: stalled probe`; `Ran 168 tests in 72.274s`, `FAILED (failures=2)`, Task exit 201. Removed both probes. The workflow's final run block executed locally under `bash -e`: `Ran 166 tests in 72.645s`, `OK`, exit 0.
3. Without shfmt (`PATH=/usr/bin:/bin`), before: `test_fast_paths ... FAIL`, `AssertionError: 2 != 0 : BLOCKED: could not parse shell command for removal checks.` After, same PATH and absolute Task binary, `ci:hooks`: `test_fast_paths (test_roles.ShellRoles.test_fast_paths) ... skipped 'shell guard tests require shfmt'`, `setUpModule (test_dangerous_shell) ... skipped 'shell guard tests require shfmt'`, exit 0. The workflow's actual run block with that PATH instead stopped at `shfmt: command not found` (exit 127), before discovery.

## Expected GitHub results

Measured with empty temporary HOME and PATH limited to the pinned shfmt binary directory and `/usr/bin:/bin`, no hc or docket CLI or installed skills. `Ran 166 tests in 72.644s`, `OK (skipped=1)`.

| File | Expected | Why |
| --- | --- | --- |
| test_block_file_write.py | 11 pass | Scratch Git and stub guard paths |
| test_branch_ticket.py | 7 pass | Scratch Git and local docket.toml |
| test_dangerous_shell.py | 24 pass | Installed shfmt, stub guard paths, inert commands |
| test_docket_owner.py | 32 pass | Installed shfmt, scratch Git, stub docket |
| test_lint_approval.py | 23 pass | Scratch Git, stub approval, system-path Python 3.14 and jq |
| test_merge_approval.py | 26 pass | Installed shfmt, scratch repositories and fake gh/docket |
| test_recorded_asks.py | 7 pass | Fixture hc and Git |
| test_roles.py | 10 pass | Fixture hc/docket, installed shfmt |
| test_stalled_go.py | 25 pass, 1 skip | Fixture hc/docket and go-state except `test_installed_go_state`: `dispatch skills checkout not installed (go-state.py missing)` |

## Review against 7614e612e90ac12a43e6ad528b4b7e2168d13b03

- Standards: fixed dprint's long YAML list before commit; diff check, formatting, secret scan and conventional commit checks passed. No open findings.
- Spec: the split follows the measured threshold. CI requires tools before allowing local skip decorators. No test body changes or unrequested hook changes. No open findings.
- Risk: a pattern matching no file could silently drop a fast test. Used named unittest modules for the seven fast tasks instead; all seven counts verified during commit. No references to removed task names found outside the old list. The runner's restricted PATH case is addressed above. No open findings. Actual hosted runner provisioning remains for the coordinator to verify on the PR.

## Final gate

`nice -n 19 task -C 4 ci:run` exit 0 on committed HEAD: 14, 11, 7, 30, 23, 7, 24, 26 and 32 tests each reported `OK`; `✅ All CI checks passed`. Main checkout `docket check`: valid, no errors, unrelated dot-78e warning. Lefthook's worktree docket check was valid with backlog/Go warnings for dot-78e, dot-a6g and dot-rv6. No preview or browser work applicable.
