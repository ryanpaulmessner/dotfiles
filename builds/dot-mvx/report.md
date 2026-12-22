# dot-mvx report

Complete. Branch `fix/dot-mvx-shfmt-timeout`, commits `71ed0df` (fix + tests) and `4497d1d` (test quoting fix). Passing HEAD: `4497d1df322ae62ebeb374b41908831bba9b9b89`. Not pushed.

## What changed

`agents/claude-hooks/docket-owner.py`:
- `docket guard paths --json` limit: 2 s → `PATHS_LIMIT = 4`.
- shfmt: was 1 s per dialect. Now every `shell_tree()` parse in one hook run shares a single `PARSER_LIMIT = 3` deadline (`parser_deadline()`, cached per process). A slow failing bash dialect cannot give zsh another full limit.
- It still fails closed. A hang, a missing tool, a failed parse or an exhausted deadline is still refused (`QueryFailure`, exit 5).
- Once docket or shfmt answers, the guard allows and refuses exactly what it did before.

`agents/claude-hooks/test_docket_owner.py`: new tests at the hook's command-line seam (see Evidence).

Scope change (coordinator, Option A): the brief targeted shfmt only. The reproduction showed `guard paths` is the step that refuses this command.

## Reproduction (before the fix)

Real hook `block-dangerous-shell.sh`, input `docket dep rm docket-dnc.11 docket-dnc.17`, cwd `/`:
- A Python audit hook shows `docket-owner.py` spawns only `docket guard paths --json` for this command. shfmt runs only after that query fails: inventory `None` → a leading `docket` word raises `QueryFailure` (around line 355), or the ambiguous-text parse runs.
- Stand-in shfmt (sleep 1.2 s, then the real shfmt), real docket: exit 0, **allowed**.
- Real shfmt, stand-in docket (sleep 2.2 s, then the real docket): exit 2, `BLOCKED: Check docket guard paths --json and run task docket:install if outdated.`
- Both slow: refused, same message.
- After the fix, the last two cases exit 0.
- I could not trigger either limit with natural load:
  - 40 serial hook runs with 32 busy loops: 0 refusals.
  - 256 runs at 64-way parallelism: 0 refusals.
  - 512 runs at 256-way: 0 refusals.
  - 1,024 runs at 768-way (hook median 4.4 s, max 7.4 s): 0 refusals.
- Idle timings: `guard paths` 8 ms. shfmt is 15 ms through the shim and 1 ms called directly. Under `ci:hooks` load, the shim was at most 32 ms.
- `pi/house-guard/test.ts` puts the shfmt binary itself on PATH, so the shim can't explain the dot-sj8 flake. `docket` is also a mise shim.

## Why 4 s + 3 s

The coordinator allowed 5 s + 4 s. I picked tighter limits:
- Even the worst load I could create stayed far below the old 1 s and 2 s limits. 4 s and 3 s are 2–3× the old limits and hundreds of times the measured latency.
- A slow outcome can only end in a refusal, so a longer wait buys nothing once a hung tool is the likely cause.
- Worst case in one run is `guard paths` 4 s + parser 3 s + the existing `git rev-parse` 3 s (`common()`) + wrapper start-up, about 10 s. That leaves at least 5 s of the 15 s hook budget.
- Measured: with docket and shfmt both hanging, the hook refused after **7.04 s**, with no leftover child processes.

`guard paths` runs at most once per hook run: `inventory()` is `@cache`d, and the existing `test_lazy_single_query` asserts a single call. No other hook script runs `guard paths`. `block-file-write.py` loads `docket-owner.py` through `runpy`, so it gets the same limits, and its tests pass.

## Evidence

The new tests need FAILURE=`sluggish` in the docket stub (sleep 2.2 s, then answer) and a `parser()` stand-in helper.

| Seam | Test | Before | After |
| --- | --- | --- | --- |
| docket slow but answering | `test_slow_paths_query` (`docket dep rm a b`) | FAIL (2 != 0, guard paths message) | ok |
| docket hangs | existing `test_failed_paths_query` (`slow`: sleep 10) | refused | refused |
| docket missing | existing `test_missing_docket` | refused | refused |
| shfmt slow but answering | `test_slow_parser` (1.2 s, then the real shfmt) | FAIL (2 != 0) | ok |
| shfmt hangs | `test_hung_parser` | refused | refused |
| shfmt missing | `test_missing_parser` (control: the same PATH plus shfmt is allowed) | refused | refused |
| shfmt fails on both dialects | existing `test_ambiguous_docket_requires_parser` | refused | refused |
| one shared parser limit | `test_parser_dialects_share_one_limit` (bash fails after 1.6 s, zsh answers after 1.6 s) | refused | refused |

Mutation check: with the limit set per dialect (`remaining = PARSER_LIMIT`), `test_parser_dialects_share_one_limit` fails (`0 != 2`). Restored afterwards.

Load run: `nice -n 19 task --concurrency 4 ci:house-guard:test` **passed 10 of 10 in a row (0 failures)**. A `nice -n 19 task --concurrency 4 ci:hooks` loop ran alongside it the whole time: 3 full runs, all exit 0.

## Review findings

- **Standards:**
  - Fixed (Minor): the stand-in wrote the real shfmt path unquoted. It now uses `shlex.quote`, in `4497d1d`.
  - Otherwise this follows the repo's guard and test style: a stand-in on PATH, checks through `block-dangerous-shell.sh`, and no environment overrides for the limits.
- **Spec:**
  - Covers the original goal and the coordinator's Option A: both limits are raised within one budget, both points have slow/hang/missing tests, and the single `guard paths` query is confirmed.
  - The limits are tighter than suggested; the reason is above. Nothing beyond that was added.
- **Risk (concurrency, shared config):**
  - A real outage now waits 4 s instead of 2 s for docket and 3 s instead of 1 s for shfmt before refusing. It never allows anything new.
  - A missing tool still fails at once with `OSError`.
  - The deadline is per process, so it doesn't leak between hook runs.
  - Timed-out children are killed by `subprocess`. After the 7.04 s worst case there were 0 leftover `sleep` processes.
- **Open, not in scope:** the removal walk's shfmt call in `block-dangerous-shell.sh` (`parse()`, around line 306) has no limit. A hang there is bounded only by the 15 s hook timeout. That still fails closed (pi reports "could not run" and Claude treats the timeout as a failure), but it is the one wait without an explicit bound. It's a possible follow-up ticket if wanted. The brief allowed only scripts with "the same shfmt limit", and this one has none.

## Final gates (HEAD 4497d1d)

1. `nice -n 19 task --concurrency 4 ci:hooks` → exit 0: `all ok` (house-guard) and `Ran 206 tests … OK`.
2. `nice -n 19 task --concurrency 4 ci:run` → `✅ All CI checks passed`.

`git status --short` shows only `?? .pi/`. That folder was untracked before this build (it holds `jev-lens.log`) and is not from the gates.

Closeout: `(cd "~/dev/dotfiles" && python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate dot-mvx --gate 'nice -n 19 task --concurrency 4 ci:hooks' --gate 'nice -n 19 task --concurrency 4 ci:run')` → `check_gate dot-mvx: ok`, `gates fix/dot-mvx-shfmt-timeout: ok`.

No test terminals were started, so there are none to remove. Nothing changes for a user beyond fewer false refusals, so there is no Try it.
