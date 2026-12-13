# dot-v8o — build report

Branch `feat/dot-v8o-lint-config-hook`, base `fa6e5e8f3c5da786b57aa7616a01f5741f2e2624`. No push, PR, merge, installation or live hook changes. The pre-existing untracked `.pi/` remains untouched. Ticket left open for the coordinator.

- `6a1434be354a44062dc0c4288a53b503762ca80c` — record the ticket first.
- `4a5711a2b395016c67f984737f9717d8a3dcc775` — hook, entry-point tests, CI and AGENTS.md notes.

## Decision and trust boundary

The coordinator explicitly chose merge-style trust after the identity stop. Docket's CLI maps `--owner` directly to the owner role (`crates/docket-cli/src/question/answer.rs:8`); history stores action/time, not authenticated answerer identity (`crates/docket-core/src/question/record.rs:27–30,46–69`). Agents must never pass `--owner` or edit answers. An agent breaking that rule could forge an accept. Verifiable owner identity in docket, bound to the accepted record, would close the gap. The fingerprint binds content, not identity. This does **not** provide the ticket's stronger guarantee against forged docket records. No agent answered or marked anything for this build.

`block-sensitive-commit.sh` calls `lint-approval.py` without changing the original secret checks or their order. It checks literal git commits in docket (main checkout named docket or committed docket prefix, including linked worktrees). NUL-delimited raw index diff against HEAD, no rename folding, no textconv or external diff. The SHA-256 covers sorted changed paths, modes, staged blob IDs for whole files and normalized workspace/member lints and profile overflow checks for manifests. Deletion has an absent staged value. Identical protected outcomes can reuse approval; dependency edits do not invalidate it. No automatic bootstrap exemption. Installed docket on PATH, outside the checkout, lists questions in the main checkout; `question show <id> --json` must still match the listed accepted confirm and exact digest in the ask. No environment or commit-message approval. Missing docket, malformed protected TOML, non-regular manifests and read errors refuse.

## Calling from pi (sk-9rl)

Spawn `python3 -I <trusted-dotfiles>/agents/claude-hooks/lint-approval.py` directly, not through a shell, with JSON on stdin: `{"cwd":"/absolute/checkout","tool_input":{"command":"git commit -m example"}}` (`cmd` also accepted). Pass the real tool cwd and full command, not just a match. Exit 0 permits this check only; any other exit or launch failure blocks, with stderr as the reason. Claude maps refusal to exit 2. Use Python 3.11+ for tomllib. No pi changes here.

## Commit forms and limits

- Ordinary commits and amend inspect the index, not unstaged files. `git add ... && git commit`, `-a`, pathspec and other potentially index-replacing forms also require protected files to equal the index. The script computes Git blob hashes from raw bytes and checks mode, existence, symlinks and untracked paths. `git ls-files --others --exclude-standard` reads ignore rules without invoking repo filters; forced add omits that exclusion. `git check-attr` reads filter/working-tree-encoding/ident settings without applying them. CRLF bytes or an active attribute count as differing, including with autocrlf=input. Stage separately and use plain commit on refusal.
- Interactive/patch/include commits, uncertain preceding Git mutations, alternate index/object overrides, and combined restaging with explicit Git directory/worktree/config overrides are refused in docket. Plain `-C`, `--git-dir`, `GIT_DIR`, linked worktrees, amend and leading cd tested. Like the other hooks this is a literal shell command check, not a sandbox: aliases, arbitrary scripts, dynamic shell evaluation, changes after the check, and direct Git plumbing are not covered. Assumes a trusted installed toolchain and PATH. A different repository named `docket` could also match.
- Original protected list only, per coordinator. `crates/docket-core/tests/corpus.py` (canonical-form oracle) and `crates/docket-core/tests/fixtures/canonical.ticket` (expected representation) are candidates if the owner later covers ticket-format regressions. Neither is lint configuration. Add exact paths to `TOOLS` in one place.

## Verification and review against base

Standards: Python stdlib and existing Bash entry point, isolated fixtures, CI task, no new deps or changes to merge/push logic. Spec: staged and approval cases below passed under the agreed trust model. Risk: editable answers, shell parsing and pre-execution timing above. `git diff --check` clean. Both commits passed lefthook, gitleaks, formatting, docket check, conventional commits and CI.

`python3 agents/claude-hooks/test_lint_approval.py`: 18 tests through the real Bash hook with temp repos; stub docket for approval. The original hook first allowed the staged lint change with restored worktree (expected red). Passing coverage:

- Changed unwrap_used, removed entry, allow, group priority, removed inheritance/member, dotted and inline spellings, malformed TOML, profile release and nested overflow changes, mixed dependency/lint edits. Equivalent lint formatting passes.
- Tool list and tree representatives added/edited/deleted, floor and expectation/test baseline, rename both ways, copy, executable and symlink changes, newline in name, manifest symlink refusal. New member exact inheritance plus source allowed, missing/extra/independent lints and disabled overflow refused.
- Root/member dependency add/update/remove including target and workspace plus lockfile; source and reasoned pixel expectation allowed. Independently ran docket `scripts/guard_text.py` on a scratch archive of `f9ac2be`: 249 tests/0 expectations passed; adding the reasoned pixel expectation failed with `expectations 1 exceed baseline 0`.
- Index vs restored worktree both directions; broken index, repo-local executable, missing/failed/malformed docket, bootstrap, local approval text/env/message, accepted/declined/open/wrong kind/wrong fingerprint, stale show, protected change invalidation and dependency stability. Ran the exact emitted ask with the installed CLI in a scratch archive: created an open confirm and still refused. No real repo questions changed.
- Other repo, renamed clone, worktree/main question location, directory options, interactive and combined commit forms, ignored vs forced untracked, deleted/changed modes, symlinks, CRLF, clean-filter marker not executed.

Median wall time over 31 paired subprocess runs per form on a scratch docket archive with an ordinary staged Rust source addition, base Bash hook vs new: plain **19.09 → 44.36 ms (+25.27 ms)**; combined add/commit **19.00 → 49.37 ms (+30.36 ms)**.

`docket check`: valid, no errors. `task ci:run` passed directly and at commit. Final hook tail:

```text
Ran 18 tests in 5.423s
OK
✅ All CI checks passed
✔ conventional commits (0.01 seconds)
✔ ci (5.50 seconds)
```

After merge: from dotfiles run `task ci:lint-approval:test` (18 tests, OK). In a disposable docket checkout, have Claude stage a comment in clippy.toml separately and attempt a commit. Expect a block with a 64-hex fingerprint and a copyable confirm command. Review the staged change, ask in that scratch main checkout and accept personally; retry unchanged to allow. Changing the staged comment must require a new fingerprint. A dependency-only commit should not prompt.
