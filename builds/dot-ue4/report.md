# dot-ue4 — ready for coordinator review

Branch `feat/dot-ue4-guard-approval-folders`, base `db37dfeb936ce41cd0a3f55ab80116f18ddbf6b3`:

- `8c0b1766e5357cd5af6ae54adecb7fa2ee938c01` — shared approval destination check, both hook messages, tests and AGENTS.md.
- `f4e5d8d5c5dcea4895a811394c0eb4f4987f04e2` — review fixes for redirects, cp and git-path.

`docket-owner.py` checks literal and resolved destinations, including the approval directory itself, in Git metadata and the effective XDG data home. No repo registration required. `block-file-write.py` reports the specific refusal. With coordinator authorization, `block-dangerous-shell.sh` maps a new helper status (4) to that refusal; status 3 and the fail-closed fallback retain their messages. No merge reader, hook registration or live settings changed.

## Evidence

Scratch PreToolUse JSON, no submitted command executed. Red: Write returned 0 instead of 2; 83 Bash subcases failed before implementation. Green: both wrappers exited 2. Actual stderr for Bash:

```text
BLOCKED: Approvals come only from the owner selecting Approve on docket's Pull requests screen. Do not ask for approval.
Command: echo x > .git/docket/approvals/o/r/1/abc.json
```

Write to the same path:

```text
BLOCKED: Approvals come only from the owner selecting Approve on docket's Pull requests screen. Do not ask for approval.
```

Actual Bash exit 0: `cat .git/docket/approvals/a`, `ls ~/.local/share/docket/approvals`, `touch .git/docket/cache`, `touch src/approvals`, `docket pull show https://github.com/o/r/pull/1`. Tests also allow copying out, reading in Python, fixtures, similarly named siblings and the inactive default data path with a custom data home. Refusal tests cover configured/unregistered repos, linked worktrees, bare Git, symlink aliases, default/custom XDG paths, Edit/Write/NotebookEdit, shell mutations and inline/heredoc Python.

## Review against base

- Standards: no open findings. Scratch Git calls use allowlisted environments without inherited GIT_*; no new registration, dependencies or machine paths. No state machine needed for path classification.
- Spec: important, fixed. Inert probes initially returned 0 for a redirect adjacent to `;`, `cp --` with a source beginning `-t`, and a `git rev-parse --git-path` substitution. Regression cases now require the specific refusal. No open findings within the literal-command model.
- Risk: no open findings in tested behavior. Safety fact verified through actual wrappers: reads and unrelated outputs remain allowed, including `cp -t` with a protected input. Existing owner and unclear-script tests still pass. Shell parsing now checks commands without record keywords too, to catch symlink aliases. No performance benchmark.

## Final gate on f4e5d8d

```text
nice -n 19 python3 -B -m unittest discover -s agents/claude-hooks
Ran 116 tests in 50.312s
OK
GOMAXPROCS=4 TASK_CONCURRENCY=4 nice -n 19 task ci:run
✅ All CI checks passed
```

`git diff --check` clean. Main-checkout docket check valid after moving ticket to in_progress. Both commits passed hooks. Only the pre-existing untracked `.pi/` remains. No Herdr terminals launched.

Not verified: installed Claude/Pi sessions, live docket window or receipt publication/merge reader (outside this slice). These are static mistake guards, not a sandbox for arbitrary programs, dynamic shell evaluation or filesystem races. No real approval directories created. Coordinator owns publication and ticket closure; no push or PR from this build.
