# dot-sj8 report: run skills' house-guard test when Claude hook files change

Status: complete. Branch `ci/dot-sj8-house-guard-test`, one commit `c3bd519`. Nothing pushed, no PR. No child sessions started, so there are no `hc kill` addresses to list.

## What changed

- `taskfiles/ci.yml`
  - Root var `SKILLS_DIR`, a `sh:` default of `${SKILLS_DIR:-$HOME/dev/utils/skills}`.
  - `house-guard:test` runs `node "$SKILLS_DIR/pi/house-guard/test.ts"`. If node is not on PATH, or `pi/house-guard/test.ts` is missing, it prints one `skip house-guard:test: …` line and exits 0.
  - `house-guard:when-hooks-staged` (internal) calls `task ci:house-guard:test` only when `git diff --cached --name-only` matches `^agents/claude-hooks(/|\.json$)`.
  - `hooks` (`ci:hooks`) gains `deps: house-guard:test`.
  - `run` (`ci:run`) gains a dep on `house-guard:when-hooks-staged`.
- `AGENTS.md` "Checks": the `ci:run` and `ci:hooks` bullets describe the new behaviour.
- Commit `c3bd519`: `ci: run skills house-guard test when Claude hooks change (dot-sj8)`.

## Evidence (the four cases)

1. Skills checkout present, node present. `task ci:hooks` exit 0. test.ts printed `all ok` (1 match in the log). unittest: `Ran 200 tests … OK`. Log: `/tmp/case1.log`, later `/tmp/g1.log`.
2. Skip paths, each exit 0:
   - `task ci:house-guard:test SKILLS_DIR=/nonexistent/skills` → `skip house-guard:test: no skills checkout (missing /nonexistent/skills/pi/house-guard/test.ts; set SKILLS_DIR)`
   - `SKILLS_DIR=/nonexistent/skills task ci:house-guard:test` → same line.
   - node missing (PATH=/tmp/nodeless with only the task symlink) → `skip house-guard:test: node is not on PATH`
   - default path with node present → `all ok`, exit 0.
3. Protected name removed from `lint-approval.py` (`'scripts/gate.sh'` out of `SCRIPTS`):
   - Default `task ci:house-guard:test` → exit 0, `all ok`. This is expected: the test reads the main checkout's hooks (`~/.claude/hooks` → `~/dev/dotfiles/agents/claude-hooks`), not this worktree.
   - `HOUSE_GUARD_HOOKS_DIR=$PWD/agents/claude-hooks task ci:house-guard:test` → exit 201, `3 FAILED` (`block bash git commit -m fixture add/edit/delete scripts/gate.sh`). This is the run that shows the new task fails on a protected-name change.
   - Reverted from a backup copy. `git diff` showed only `taskfiles/ci.yml` and `AGENTS.md` before the commit.
4. `task ci:run` scoping (`[ci:house-guard:test]` line in the log counts runs):
   - Nothing staged → 0 runs, `✅ All CI checks passed`.
   - `agents/claude-hooks/lint-approval.py` staged (temporary comment line) → 1 run, `all ok`, `✅ All CI checks passed`. Then unstaged and restored from backup.

## Gates (HEAD `c3bd519`, worktree root)

1. `nice -n 19 task --concurrency 4 ci:hooks` → exit 0. `Ran 200 tests … OK`, `all ok`.
2. `nice -n 19 task --concurrency 4 ci:run` → exit 0, `✅ All CI checks passed`. The commit-msg hook also ran `ci:run` at commit time (exit 0).
3. `nice -n 19 task --concurrency 4 ci:fmt:check` → exit 0.

`git status --short` shows `?? .pi/` only. `.pi/` was untracked before I started (it holds `jev-lens.log`), and I did not commit it. It is not from the gates.

Closeout recording: `(cd "~/dev/dotfiles" && python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate dot-sj8 --gate 'nice -n 19 task --concurrency 4 ci:hooks' --gate 'nice -n 19 task --concurrency 4 ci:run' --gate 'nice -n 19 task --concurrency 4 ci:fmt:check')` → `check_gate dot-sj8: ok`, `gates ci/dot-sj8-house-guard-test: ok`.

## Deviations from the brief

- `SKILLS_DIR` is a file-level var with a `sh:` default that reads the environment. In Task 3.55, a task-level `vars:` entry ignores `SKILLS_DIR=` on the command line. A file-level `{{.HOME}}` var also ignored it. The `sh:` form honours the CLI form and the env form (both verified above).
- The `ci:run` path gate calls `task ci:house-guard:test` with the root-qualified name. The bare name `house-guard:test` failed from the shell command in the included file (exit 200, found in the first `ci:run` attempt and fixed before the commit). Noted in a comment.
- Case 3 as literally written only fails when the worktree's hooks are tested, which needs `HOUSE_GUARD_HOOKS_DIR`. The task does not set that (see residual risk).

## Review notes

Code review was run in this session on the diff against `eb509c5` (Standards, Spec, Risk). No subagents.

- Standards: the task names follow the file's `hooks` / `hook-file` pattern. `house-guard:when-hooks-staged` is internal with a comment. No Critical or Important findings. Fixed: the bare nested task name (above).
- Spec: all four cases verified (above). The AGENTS.md bullets match the behaviour. The brief's "`ci:run` skips otherwise" holds through the staged-path gate.
- Risk: no persistence, wire formats, public APIs or concurrency changes. New public surface: task names `ci:house-guard:test` and `ci:house-guard:when-hooks-staged`, and the `SKILLS_DIR` env override. Dep execution is concurrent, and the house-guard test writes nothing into the repo.

Open risk (not fixed; it follows from the brief's design):

- Coverage gap. The test only checks the main checkout's live `~/.claude/hooks`. A PR that breaks a hook is not tested against its own change, because the worktree's `agents/claude-hooks` isn't used. Local runs test whatever the main checkout has. On GitHub, `ci:hooks` always skips the test (no skills checkout on the runner), so the CI check adds no coverage there. The task does catch breakage of the main checkout's hooks at commit or CI time on the dev machine.
- Option for the coordinator: set `HOUSE_GUARD_HOOKS_DIR` to the worktree's `agents/claude-hooks` in this task. The test already reads that env var, so `test.ts` stays unchanged. Not done; it changes what the check covers. Your call.

Unverified:

- Added time per hook-file commit was not measured separately. The whole `ci:hooks` run was 131 s, and the house-guard test is a part of that.
- The test's pass on skills main is taken from the brief; I didn't check skills' main branch directly.

## Try it

No user-facing change, so no preview, walkthrough or recording. The Design section says nothing a user sees changes.

## Remaining work

None in the brief. Ticket status and the epic close are the coordinator's. Publication and the PR are the coordinator's too.
