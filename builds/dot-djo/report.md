# dot-djo report

Complete. Branch `fix/dot-djo-remover-position`, one commit `eb69a1c1ab90a6194a4d7a091482ec98e74deb99`, on top of 971765f.

## What changed

The fix is in `agents/claude-hooks/docket-owner.py`:

- **Command position.** `words` holds one simple command, because `check()` splits commands at `; & | ( ) newline` and backticks. The new `heads(words)` returns the indices of words that are being run as commands:
  - It skips leading `NAME=value` assignments. The first word left is the program.
  - **Known wrappers** pass through to the command they run. The wrappers are `sudo`, `doas`, `env`, `xargs`, `nice`, `timeout`, `command`, `exec`, `nohup` and `time`. The data table `WRAPPERS` lists which of their options take a value and which don't. The value options follow the shell guard's `option_values`. `env`/`sudo` assignments and `timeout`'s duration are skipped too.
  - `find -exec/-execdir/-ok/-okdir` passes through to the command it runs.
  - **Data programs** (`OPERANDS`: echo, printf, grep, rg, cat, ls, which, test and similar), writers, removers and `command -v/-V` stop the walk. Their arguments are data.
  - **Fail closed.** An unknown program counts every later word as a possible command, as the old code did. So do an unknown wrapper option, `rg --pre`, `fd -x/--exec`, and `ssh`/`watch`/`parallel`.
- `removals()` and `destinations()` now look only at those positions. The redirect scan in `destinations()` still covers every word. Applying the same rule to `WRITERS` in `destinations()` changed no existing verdict: every existing test passes unchanged.
- **Two gaps the seams exposed, both fixed:**
  1. `find . -exec rm -rf {} +` used to pass the owner guard, because only `-delete` made find's start points removal targets. A remover or `mv` run by `-exec` now does too. This matches the existing `-delete` rule. One consequence: `find . -name '*.pyc' -exec /usr/bin/rm {} +` is refused at a repo root, exactly as `find . -name '*.pyc' -delete` already was.
  2. `destinations()` counted `find` as a writer only with `-delete` or `-exec`. It now also counts `-execdir`, `-ok` and `-okdir`. Before, `find . -execdir /usr/bin/rm -rf {} \;` passed both guards.
- `trash` and `trash-put` are added to `WRITERS` and `REMOVERS`. These are the same two lines as dot-qlz (PR 129), so the merge is identical on both sides.

In `test_docket_owner.py`:

- A new `owner()` helper runs `docket-owner.py` alone in the sandbox. This follows answer A from the coordinator.
- `test_remover_words_as_data` covers seam 1.
- `test_removers_in_command_position` covers seam 2, plus forms of writers in command position.

## Evidence

- **Red first.** Before the change, seam 1 failed for `grep -r unlink .`, `rg -n rm .`, `echo rm .`, `printf '%s' rm .`, `command -v rm .`, `rg -n shred .`, `echo mv .git /tmp/x`, `grep -rn rmdir .git/docket` and `echo touch .git/docket/go/x`. The owner guard returned 1 for each. Seam 2 failed for `find . -exec rm -rf {} +`, `find . -execdir /usr/bin/rm -rf {} \;`, `trash .` and `echo x | sudo trash-put .`, which the owner guard returned 0 for. That was 24 failures in total. `grep -r trash .` passed before only because `trash` wasn't a remover yet.
- **Seam 1, allowed.** The owner guard alone returns 0 at the configured repo root for `rg -n rm .`, `grep -r unlink .`, `grep -r trash .`, `echo rm .`, `printf '%s' rm .`, `git grep -n rm .` and `find . -name rm -print`.
  - At the full hook, `grep -r unlink .`, `grep -r trash .`, `rg -n shred .` and `echo mv .git /tmp/x` pass.
  - `rg -n rm .` and `echo rm .` are still refused at the full hook, but only by the shell guard's deliberate bare-rm rule ("bare rm is blocked"), which the test asserts.
- **Seam 2, still refused.** All 13 listed forms are refused by the owner guard alone (exit 1) and by the full hook with the owner message. So are these extra forms:
  - `X=1 /usr/bin/rm -rf .` and `sudo -u root -E env -i nice timeout -s KILL 5 rm -rf .`
  - `xargs -0 -n 1 rm -rf <<< .`, `xargs -I{} rm -rf {} <<< .`, `nohup unlink .` and `exec -a x rmdir .git/docket`
  - `find . -execdir ...` and `find ... -ok rm ...`
  - unknown wrappers and options: `mywrap rm -rf .`, `sudo --unknown echo rm -rf .`, `sudo -En echo rm -rf .`, `timeout --what 5 echo rm -rf .`, `sudo - echo rm -rf .`
  - `> out rm -rf .`, `grep x; rm -rf .` and `echo $(rm -rf .)`
  - `rg --pre rm .`, `fd -x rm -rf . .` and `time -p command -- rm -rf .`
  - `mv .git /tmp/x` and `sudo mv .git /tmp/x`
  - writers: `sudo touch .git/docket/go/x`, `env X=1 tee questions/q.md`, `mywrap touch steps/s` and `xargs touch .git/docket/go/x`
- **Seam 3.** All 52 existing `test_docket_owner` cases pass unchanged (54 tests with the two new ones). `test_dangerous_shell` is unchanged and passes within `ci:hooks`.

## Review

- **Standards.** The new code is data-driven, as the repo asks: tables (`OPERANDS`, `WRAPPERS`) plus one small walk. There is no import from `block-dangerous-shell.sh`; I copied its option-value rules and noted where they came from. I only touched the two allowed files. No new line passes 120 characters; the longer ones were already there. Nothing open.
- **Spec.** The goal holds, interpreted as answer A. The full-hook `rm` cases are refused by the shell guard by design. The decisions in the brief are honoured: unknown words fail closed, and the `WRITERS` rule is applied to `destinations()` with no verdict changes.
- **Risk.** No persistence, wire formats or concurrency are involved.
  - Fixed: the two find gaps above.
  - Open, minor: a data program's argument could be a value that `wrapped_command` misreads. I covered this by failing closed on any wrapper option that isn't in the table.
  - Open, minor: shell keywords (`if`, `then`, `do`, `{`) count as unknown programs. In `for f in x; do echo rm .; done` the guard still scans the words after `do`. That is a false positive, but the guard has always behaved this way. I didn't change it, to keep scope tight.
- **Unverified.** I only exercised the live guard through the test sandbox, as the brief requires. No seam command ran outside it.

## Discovered work

`scripts/test_codex_hooks.py` `Registration.test_broken_app_server_fails` is flaky. It failed 1 of 3 times when run on its own, with `[Errno 32] Broken pipe` instead of `app-server exited`. It failed my first commit's `ci:run`, then passed when the commit was retried. It is unrelated to this change.

## Final gates

At HEAD `eb69a1c1ab90a6194a4d7a091482ec98e74deb99`, run from the worktree root:

1. `nice -n 19 task --concurrency 4 ci:hooks`: exit 0. `Ran 233 tests ... OK`, and the house-guard test printed `all ok`.
2. `nice -n 19 task --concurrency 4 ci:run`: `✅ All CI checks passed`.

`git status --short` is clean.

Recorded with `closeout.py gate dot-djo --gate 'nice -n 19 task --concurrency 4 ci:hooks' --gate 'nice -n 19 task --concurrency 4 ci:run'`. Output: `check_gate dot-djo: ok`, `gates fix/dot-djo-remover-position: ok`.

I started no test sessions or child terminals.
