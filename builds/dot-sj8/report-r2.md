# dot-sj8 report, round 2: test this checkout's hooks

Status: complete with one open finding (intermittent test failure, below). Branch `ci/dot-sj8-house-guard-test`, commit `df7bc93` on top of `c3bd519`. Nothing pushed, no PR. No child sessions started, so no `hc kill` addresses.

## What changed

- `taskfiles/ci.yml`: `house-guard:test` now runs node with `HOUSE_GUARD_HOOKS_DIR="{{.ROOT_DIR}}/agents/claude-hooks"`. `test.ts` is unchanged. The task description now says "this checkout's Claude hooks".
- `AGENTS.md` "Checks" (`ci:hooks`): the test runs against this checkout's `agents/claude-hooks` via `HOUSE_GUARD_HOOKS_DIR`. The "live `~/.claude/hooks` (the main checkout, not this worktree)" sentence is gone.

## Evidence

Case 1 (`task ci:hooks`, skills present): exit 0. `all ok` printed once. unittest `Ran 200 tests … OK`.

Case 2 (skip lines, both exit 0):
- `task ci:house-guard:test SKILLS_DIR=/nonexistent/skills` → `skip house-guard:test: no skills checkout (missing /nonexistent/skills/pi/house-guard/test.ts; set SKILLS_DIR)`
- node missing from PATH → `skip house-guard:test: node is not on PATH`

Case 3 (no manual env var):
- Removed `'scripts/gate.sh'` from `SCRIPTS` in `lint-approval.py`. `task ci:house-guard:test` exit 201, `3 FAILED` (`FAIL block bash git commit -m fixture add/edit/delete scripts/gate.sh`). This proves the test now reads the worktree's hooks.
- Restored from a backup copy. `task ci:house-guard:test` exit 0, `all ok`. `git diff` on `agents/claude-hooks` is empty.

Case 4 (`ci:run`):
- Nothing staged: 0 house-guard runs, `✅ All CI checks passed` (exit 0).
- `agents/claude-hooks/lint-approval.py` staged (temporary trailing comment): house-guard ran in 3 attempts. 2 passed (`all ok`, `All CI checks` / exit 0). 1 failed (exit 201, one case; see Open findings). Unstaged and restored after each attempt.

Gates (HEAD `df7bc93`, worktree root):
1. `nice -n 19 task --concurrency 4 ci:hooks` → exit 0, `all ok`, unittest `Ran 200 tests … OK`.
2. `nice -n 19 task --concurrency 4 ci:run` → exit 0, `✅ All CI checks passed`. The commit-msg hook ran `ci:run` too (exit 0).
3. `nice -n 19 task --concurrency 4 ci:fmt:check` → exit 0.

`git status --short` shows `?? .pi/` only. `.pi/` was already untracked before round 1 (it holds `jev-lens.log`). It is not from the gates and is not committed.

Closeout: `(cd "~/dev/dotfiles" && python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate dot-sj8 --gate 'nice -n 19 task --concurrency 4 ci:hooks' --gate 'nice -n 19 task --concurrency 4 ci:run' --gate 'nice -n 19 task --concurrency 4 ci:fmt:check')` → `check_gate dot-sj8: ok`, `gates ci/dot-sj8-house-guard-test: ok` at `df7bc93`.

## Open finding: intermittent failure in the house-guard test when hook files are staged

One house-guard run failed in `ci:run` (case 4 attempt 1): `FAIL allow docket dep rm docket-dnc.11 docket-dnc.17`, exit 201, `1 FAILED`. Two other ci:run attempts and three standalone `task ci:house-guard:test` runs (two after the failure) passed. The failure is not caused by the staged change, which only appends a comment line.

Likely cause, not proven: `agents/claude-hooks/docket-owner.py` `shell_tree()` runs `shfmt -ln <dialect> --to-json` with `timeout=1`. The `TimeoutExpired` exception is not caught (only `CalledProcessError` and the parse-failure path are), so the guard exits non-zero and an allow case fails. The `docket dep rm` path goes through this parse. Under `ci:run`'s parallel load a 1-second shfmt start could exceed that limit. I could not reproduce it on demand without adding machine load, which I did not do.

Why it is open: `docket-owner.py` is a guard, and the brief keeps guards off limits. I did not change it. The gates did not hit it: gate 1 runs house-guard alone, and gates 2 and 3 stage nothing that triggers it.

Decision needed from the coordinator (not built):
- Option A: a separate ticket to make the guard tolerant of a slow shfmt (for example, catch `TimeoutExpired` and treat it as a retry, or raise the limit). Owner: whoever owns the guards (dot-9iw touches `docket-owner.py`, so coordinate with it).
- Option B: accept the flake and leave the test as is. Commit-time and CI runs of hook-file changes may then fail intermittently.

Recommendation: A, because a false block on a legitimate hook change is the cost in Option B. I have not sent a separate question; this report is the question. Tell me which option to take.

## Review notes

Code review, run in this session without subagents, on the diff against `eb509c5` (Standards, Spec, Risk).

- Standards: the task keeps the file's `hooks` / `hook-file` pattern. The env var is set inline on the command, so it doesn't leak to other tasks. No Critical or Important findings.
- Spec: round-2 items 1–5 are done. Case 3 now fails with no manual env var. Case 4 is verified in ci:run (2 of 3 attempts; the failure is the open finding). `ROOT_DIR` resolves to the worktree root, which the case 3 failure proves.
- Risk: no persistence, wire formats or public APIs changed. The new env var (`HOUSE_GUARD_HOOKS_DIR`) is set only for the house-guard task, and it points at the checkout's own hooks.
- Open: the intermittent test failure (above).

Unverified:
- The shfmt-timeout cause is inferred from the code, not reproduced under load.
- The number of attempts is small (3 staged runs). The flake rate is unknown.

## Try it

No user-facing change. No preview, walkthrough or recording.

## Remaining work

- Coordinator decision on the open finding (Option A or B above).
- Ticket status and publication are the coordinator's.
