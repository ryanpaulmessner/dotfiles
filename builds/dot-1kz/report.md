# dot-1kz report: guard docket's new review record

Branch `fix/dot-1kz-review-record` (worktree `~/dev/dotfiles-review-record`), commit `5ef35ce`, based on `e6747f6`.

## What changed

- `agents/claude-hooks/docket-owner.py`: MINIMUM `git_common` gains `'docket/review'`. One line.
- `agents/claude-hooks/test_docket_owner.py`: new `test_review_record_is_built_in`, modelled on dot-9iw's `test_work_branch_is_built_in`. It checks:
  - `touch .git/docket/review` is refused from an answer that omits `docket/review`;
  - the same write is refused on fallback (`FAILURE=old`);
  - a write under `.git/docket/review/a` from a linked worktree is refused on fallback;
  - `docket review report demo-1 --note notes/a.md` stays allowed on the live answer. It is an agent command, so it is not added to `owner_commands`.
- Nothing else. No owner command, no owner flag, no new rule.

## Evidence

Seam 1, red first:
- Before the change, the test failed: the three `docket/review` writes exited 0 (expected 2). The first run also exposed a mistake in my own test, which I fixed: `docket` commands are refused on fallback by design, so the `review report` check now uses the live answer.
- After the change: `python3 -m unittest agents/claude-hooks/test_docket_owner.py` → 53 tests OK.

Seam 2: see the finding below.

Gates, at `5ef35ce`, run in order from the worktree root:
1. `nice -n 19 task --concurrency 4 ci:hooks` → exit 0. 232 tests OK, house-guard suite `all ok`.
2. `nice -n 19 task --concurrency 4 ci:run` → `✅ All CI checks passed`. The commit hook also ran this and passed.

`git status --short` after the commit: `?? .pi/` only. `.pi/jev-lens.log` was there before this build started and is harness runtime state. I did not commit or delete it.

Closeout record: `closeout.py gate dot-1kz` with the two gates above → `check_gate dot-1kz: ok`, `gates fix/dot-1kz-review-record: ok`, at HEAD `5ef35ce`. The first attempt hit my 120-second tool timeout; the second run, with a longer timeout, completed with exit 0.

## Seam 2 finding: review verdicts are already covered, no rule added

The review question kind's verdicts (Accept, Send back) are protected by existing rules, so no new rule was added:

- **Store.** A verdict is the answer on a review question record in `docket/questions`. That path is in MINIMUM `git_common` and in the live answer. Source: docket `aae8c51c` (the #411 merge), `question/store.rs` and `question/record.rs`.
- **Writer.** The only writer is the window's results card (`docket-window/src/results.rs:640`, `store.respond(&card, Action::Review(verdict))`).
- **CLI.** `docket question answer` has no review arm (`docket-cli/src/question/answer.rs`). It is also in the live `owner_commands`, so the guard refuses it for agents.
- **Window send.** `docket ui send answer` has no review response. The wire `Response` enum has no review variant (`docket-wire/src/lib.rs`). `answer` is in `owner_ui_send`, so it is refused for agents anyway.
- **Core rule.** `record.rs` already makes a review agent-unanswerable: non-owner events on a review are `AgentAnswer`, `Accept` on a review is refused, and `Write` on a review is refused.

**The real gap was draft comments.** `.git/docket/review/<question>.json` holds the owner's draft comments (`Drafts`, `question/review.rs:422`), and that is the path this change closes.

Caveats on the finding:
- I checked docket source at `aae8c51c`, the #411 merge found in the local clone. The local clone's `origin/main` is at #207, and `docs/guard-facts.md` (which the brief names) is not present in either.
- The installed `docket question new --kind` lists `confirm, choice, design, multi, text`, with no `review`. The review kind is not yet live in the installed binary. The guard path `docket/review` is already in the installed `guard paths` answer.

## Review notes

- **Standards:** no findings. The change copies the dot-9iw pattern and keeps the MINIMUM formatting.
- **Spec:** matches the ticket. Only `git_common` changed; no owner command or flag was added, as the ticket's decisions require.
- **Risk:**
  - Persistence, wire formats, public APIs, shared config, concurrency: none touched.
  - MINIMUM is the fallback set, and it is a union with live answers. The change only tightens.
  - The live `~/.claude/settings.json`, `task claude:hooks`, and the docket repo were not touched.
- **Critical / Important findings:** none open.

## Discovered work (not built here; report only)

- The installed docket's live `git_common` includes `docket/jev`, which is not in MINIMUM. This is outside dot-1kz's scope (only `docket/review`), so I did not add it. The coordinator should decide whether it needs a ticket.

## Remaining work

None for dot-1kz. The coordinator publishes the branch.

## Commits

- `5ef35ce` fix(dot-1kz): guard docket/review as a built-in record
