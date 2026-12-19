# dot-xpw report: guard owner records in their new docket location

Status: complete. One commit on `fix/dot-xpw-owner-records`: `07b53a9` (base 850674c). Nothing pushed.

## What changed
`agents/claude-hooks/docket-owner.py`:
- `read_inventory` accepts exactly two key sets: today's, or the sh3.7 set (`legacy_git_common`, `owner_records`, `owner_record_names` in place of `git_common`). Anything else is still a `QueryFailure`.
- With the new set, `legacy_git_common` becomes `git_common` (then topped up with MINIMUM as before). `owner_records` must equal `str(<data_root>/records)`, checked the same way as `config` and `data_root`. `owner_record_names` must be a list of names matching the same pattern as the other path lists. Both keys are then dropped, so the rest of the guard sees one shape.
- `MINIMUM['data']` gains `records`. `check_data_path` already refuses anything under `<data_root>/<name>`, so the whole records folder is protected for live answers of either schema and on fallback. Names outside `owner_record_names` are covered too.
- The list check moved into a `name_list` helper so it can run on `owner_record_names` as well. Its behaviour is unchanged.

`agents/claude-hooks/test_docket_owner.py`:
- The stub's `sed` now replaces `DATA_ROOT` globally, because the new answer has it twice. `file_check` takes an optional `env`. When that env forces fallback, the empty-stderr assertion is skipped.
- New tests:
  - `test_owner_records_answer` (seam 1). The new answer is accepted with no fallback: `docket ready` is allowed, stderr is empty and live-only entries (`future act`, `ui send confirm`, `.git/docket/future`) apply. Writes are refused for `<records>/<repo>-<key>/go`, a nested file, a new file, the repo folder and `records` itself (file tool and shell), as well as `.git/docket/go` and a linked worktree's `steps/s`. `README.md` and `records-old/a` pass.
  - `test_invalid_owner_records_answer` (seam 3). The valid new answer is allowed. Each of these mutations falls back: both `git_common` and `legacy_git_common`; an extra key; a missing `owner_record_names`, `owner_records` or `legacy_git_common`; `owner_records` set to `DATA_ROOT/other`, a trailing `/`, a relative path, null or a list; `owner_record_names` given as a string, `[1]`, `../escape`, `go/..` or `bad name`; a bad `legacy_git_common` value. On fallback `docket ready` is refused (`task docket:install`) and `touch ordinary` is allowed.
  - `test_fallback_covers_owner_records` (seam 4). With docket failing, writes under `<data_root>/records` (file tool and shell) are refused and `README.md` passes.
  - Seam 2 (old schema): all 38 existing tests pass unchanged.

AGENTS.md is unchanged. Its line "protect … docket's data under `$XDG_DATA_HOME`" already covers `docket/records`.

## Evidence
- Red before the change: the three new tests gave `FAILED (failures=23)`, log at `builds/dot-xpw/red.log`. Causes:
  - Fallback stderr appeared on the new answer.
  - `docket ready` and `docket future act` were refused.
  - Record writes were allowed, both live and on fallback.
  - The valid-answer check in the seam-3 test failed.
- Caveat on seam 3: its per-mutation rejection assertions passed before the change too, because the old code rejected every new-schema answer. Only its leading "valid answer accepted" assertion was red.
- Green after: `python3 -B -m unittest test_docket_owner` ran 41 tests, OK.
- Real sh3.7 binary: `~/dev/utils/docket-ownerrecords/target/debug/docket` first on PATH, with scratch `XDG_CONFIG_HOME`/`XDG_DATA_HOME` under `/tmp`:
  ```
  inventory fell back: False
  git_common: ['docket/approvals', 'docket/build-limit', 'docket/go', 'docket/hold', 'docket/kept', 'docket/migrated', 'docket/questions', 'docket/steps']
  data: ['approvals', 'pulls', 'records', 'remote', 'requests.json', 'sent-back', 'signed-approval']
  refused: /tmp/tmp.i4lWe2zhS2/d/docket/records/dotfiles-abc123/go
  refused: /tmp/tmp.i4lWe2zhS2/d/docket/records/dotfiles-abc123/go/demo-1
  allowed: /tmp/README.md
  shell hook exit 2 : touch /tmp/tmp.i4lWe2zhS2/d/docket/records/dotfiles-abc123/go
  shell hook exit 0 : docket ready        (fallback would refuse this)
  shell hook exit 0 : touch /tmp/README.md
  ```
  No fallback message appeared on stderr.

## Review notes
- **Standards:** matches the file's style: module-level built-ins, `QueryFailure` for every rejection and no new dependencies. The validation loop moved into a helper only because it now has a second caller.
- **Spec (dot-xpw and the brief's decisions):**
  - Both schemas are accepted and anything else is rejected.
  - `legacy_git_common` is normalised to `git_common` and topped up.
  - `owner_records` is checked against `data_root/records`.
  - `owner_record_names` is validated.
  - The whole folder is protected.
  - `records` was added to `MINIMUM['data']`. The other MINIMUM lists are unchanged.
  - The fallback rule (dot-q-dc299288709bc930) still holds: docket commands are refused on fallback.
  - No open findings.
- **Risk (guard and wire format):**
  - Nothing is loosened. Old-schema answers now also protect `<data_root>/records`, a small tightening.
  - Inside a python or heredoc script whose destination the guard can't resolve, `mentions_record` now treats text containing `docket/records` as a record mention when the live inventory is used. That is also a tightening.
  - Consumers outside this repo (skills house-guard `check-file.py`/`agy-hook.py`) call only `file_write`, whose interface is unchanged.
  - `owner_record_names` is validated and then discarded, by design: folder-wide protection makes the list unnecessary.
  - No Critical or Important findings.
- **Unverified:** the pi house-guard (sk-em2) end to end with the new docket. That is out of scope here.

## Final gates (HEAD 07b53a9)
1. `nice -n 19 task --concurrency 4 ci:hooks`: 200 tests OK. Log at `builds/dot-xpw/ci-hooks.log`.
2. `nice -n 19 task --concurrency 4 ci:run`: `✅ All CI checks passed`. Log at `builds/dot-xpw/ci-run.log`.

Recorded with `closeout.py gate dot-xpw --gate 'nice -n 19 task --concurrency 4 ci:hooks' --gate 'nice -n 19 task --concurrency 4 ci:run'`, which printed `check_gate dot-xpw: ok` and `gates fix/dot-xpw-owner-records: ok`.

`git status --short` shows only `?? .pi/`. It holds `.pi/jev-lens.log`, the pi harness's session log, which was already there before this build started. The gates left no files.

## Remaining work
None for dot-xpw. It must merge and be installed before docket installs sh3.7, as the ticket says. No test sessions were started, so there is nothing to `hc kill`.
