# dot-zxb report: time limits on the guards' git calls

Status: complete. One commit on `fix/dot-zxb-git-limits`: `3f08680498a9ae9345b911215cc5901f15497212`. Not pushed.

## What changed

- `agents/claude-hooks/branch-ticket.py`: `git rev-parse --show-toplevel` now has a timeout. All lookups in one run share a single deadline (`GIT_LIMIT = 1` s, cached `git_deadline()`). On timeout the hook refuses with: `git did not answer within 1 second, so the branch name could not be checked for a ticket id. Try the push again once git responds.` Before this change a hung git waited until the hook timeout. A git that eventually returned nothing **allowed** the push (fail open). Missing git and `CalledProcessError` still fail open, as before.
- `agents/claude-hooks/docket-owner.py`: added one `git()` helper, used by `common()` and `checkout_record()`. All git calls in a run share one deadline (`GIT_LIMIT = 2` s), so N lookups can't add up to N × 3 s. A timeout raises `GitTimeout`, a subclass of `QueryFailure` with a message that names git:
  - `block-file-write.py` (Claude Edit/Write/NotebookEdit) prints `BLOCKED: git did not answer within 2 seconds, so the guard could not tell whether this path is a docket record. Try again once git responds.`
  - In `main()`, `GitTimeout` returns exit status 1. That is the same status a timeout produced before, so the shell wrapper still shows its usual "Owner action or unclear target" refusal and not the misleading `task docket:install` advice that status 5 would trigger.
  - `checkout_record()` no longer turns a timeout into "assume record" (`True`). It refuses at once instead of starting a second wait in `common()`.
- **Shared deadline vs caching:** I used a shared deadline. `common()` was already cached. The two calls in the measured 10.05 s case ask different questions (`--show-toplevel` vs `--git-common-dir`), so caching couldn't merge them. `configured()` also makes one call per configured repo (7 on this machine). Only a shared deadline bounds all of those calls.
- New test file: `agents/claude-hooks/test_git_limits.py`. It puts a stand-in `git` on PATH that logs each call, then hangs or sleeps `STAND_IN` seconds and hands over to the real git. The stand-in's switch isn't a `GIT_*` variable because docket-owner strips those. The test env is built from scratch, so no inherited `GIT_*` variables reach it.

## Evidence

### Seams (TDD)

| Seam | Test | RED at base 30c5fb0 | GREEN |
|---|---|---|---|
| 1 hung git, push | `test_hung_git_refuses_push_naming_git` | `AssertionError: 0 != 2` (push **allowed** after a 30 s wait) | ok |
| 1 pushes share the limit | `test_pushes_share_one_git_limit` (0.7 s/call, 2 pushes) | `0 != 2` | ok |
| 2 hung git, file write `questions/a` | `test_hung_git_refuses_record_write_naming_git` | message was `Owner action or unclear target…`, not git | ok |
| 2 lookups share one deadline | `test_record_lookups_share_one_git_limit` (1.2 s/call: each call fits in 2 s, the sum doesn't) | `0 != 2` (allowed after 3.6 s) | ok, 2 git calls logged |
| 2 shell `touch questions/a`, hung git | `test_hung_git_refuses_shell_record_write` | `6.06 s not less than 3.5` | ok |
| 3 slow but answering (0.2 s/call) | `test_slow_git_keeps_verdicts`: push demo-1 allowed, docs/guide refused with the ticket message, scratch push allowed; Write `questions/a` refused in the configured repo and allowed in scratch; README allowed; shell `touch questions/a` same | passed (baseline) | ok |
| 4 missing git | `test_missing_git`: record writes refused (file tool and shell); push allowed by branch-ticket as today | passed (baseline) | ok |

Mutation check: removing `@cache` from both `git_deadline()` functions (one limit per call) fails exactly `test_pushes_share_one_git_limit` and `test_record_lookups_share_one_git_limit`.

On seam 4, a push with git missing is **allowed** today and still is. branch-ticket fails open on a missing git, and the push itself can't run without git. The brief said "refused as today". Record writes are the paths that refuse today with git missing, and they still do.

### Measured worst case (`/tmp/dot-zxb-measure/measure.py`, stand-in git/docket/shfmt, this machine)

```
  1.05 s  exit 2  push, git hung                                   | BLOCKED: git did not answer within 1 second, …
  2.04 s  exit 2  file write questions/a, git hung                 | BLOCKED: git did not answer within 2 seconds, …
  6.06 s  exit 2  file write questions/a, docket+git hung          | (fallback notice, then BLOCKED: git did not answer …)
  6.06 s  exit 2  shell touch questions/a, docket+git hung         | BLOCKED: Owner action or unclear target …
  8.76 s  exit 2  heredoc+record+push, docket 3.9 s, shfmt 2.8 s, git hung
  8.99 s  exit 0  heredoc+record+push, docket 3.9 s, shfmt 2.8 s, git 0.55 s/call (all pass)
  7.99 s  exit 0  heredoc+record+push, docket 3.9 s, shfmt 2.8 s, git 0.3 s/call (all pass)
```

Before the change: 10.05 s for the docket+git hung write (dot-dci's measurement), over 25 s for a hung push, and 6.06 s for a shell record write with only git hung.

- Measured worst case: **8.99 s**.
- Theoretical bound with every stage answering just under its limit: docket 4 + parser 3 + docket-owner git 2 + branch-ticket git 1 + removal parser 3 (the limit dot-dci added on main) = 13 s plus Python start-up. That is inside 15 s, but with little margin.
- Real `git rev-parse` here takes 0.5–0.7 ms per call, so the limits are about 1000 times the normal cost.

### Gates (worktree root, HEAD 3f08680498a9ae9345b911215cc5901f15497212)

1. `nice -n 19 task --concurrency 4 ci:hooks`: exit 0. House-guard `test.ts` printed `all ok`. The Python suite ran 213 tests: `OK`. Log: `/tmp/dot-zxb-measure/ci-hooks.log`.
2. `nice -n 19 task --concurrency 4 ci:run`: `✅ All CI checks passed`. It also passed in the commit-msg hook.

Recorded with:
`(cd ~/dev/dotfiles && python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate dot-zxb --gate 'nice -n 19 task --concurrency 4 ci:hooks' --gate 'nice -n 19 task --concurrency 4 ci:run')` → `check_gate dot-zxb: ok`, `gates fix/dot-zxb-git-limits: ok`.

`git status --short` shows only `?? .pi/`. That folder holds `.pi/jev-lens.log`, written by this pi session's harness. It was there before I started and isn't from the gates.

## Review notes

**Standards:** Followed the dot-mvx/dot-dci pattern: a module limit, a cached `*_deadline()` and a named timeout message. Guards still fail closed. The tests strip inherited `GIT_*` by building env from scratch. No line over 120 characters added. No findings.

**Spec (dot-zxb):**
- Hung or slow git can no longer reach the 15 s budget: met.
- A hung push refuses in about 1 s with a message naming git: met.
- Claude file-tool record write refuses in about 2 s with a message naming git: met.
- Verdicts stay the same while git answers within the limits: met.
- **Open (Important, out of scope):** a shell-command record write (`touch questions/a`) now refuses in 2 s instead of 6 s. The message is still the generic "Owner action or unclear target", because `block-dangerous-shell.sh` discards docket-owner's stderr and maps exit statuses to fixed text. That file was off limits (dot-dci). Discovered work: have the wrapper show a git timeout, for example with a dedicated exit status.

**Risk:**
- Pi house-guard (`skills/pi/house-guard/check-file.py`) catches `ValueError` and prints a generic "ask the owner" message. Before this change a git timeout surfaced there as `TimeoutExpired: Command '['git', …]' timed out after 3 seconds`, which named git. Now it shows the generic text. The verdict (refuse) is unchanged and the refusal is faster. Discovered work in the skills repo (off limits here): have check-file.py print `QueryFailure` messages.
- A git that needs more than 2 s total across all of docket-owner's lookups (7 configured repos plus targets), or more than 1 s for branch-ticket, now refuses where it used to wait and allow. That is the intended trade.
- A hung git now always refuses through `checkout_record`. Before, a slow-then-answering second call could sometimes allow.
- No persistence, wire-format or public API changes. The exit statuses of `docket-owner.py` are unchanged.

## Remaining work (for the coordinator to file)

1. `block-dangerous-shell.sh`: name git when docket-owner's git lookup times out. Today it shows the generic refusal.
2. skills `pi/house-guard/check-file.py`: print `QueryFailure`/`GitTimeout` messages instead of the generic `ValueError` text.

No child sessions started; no terminals to kill.
