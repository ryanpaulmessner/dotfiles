# dot-ufr — ready for coordinator verification

Branch `fix/dot-ufr-merge-approval-by-pr-repo`, base `bb4b2dba153c3840a2fa812886d88942f12837f6`:

- `ffb1c20138a7f01625f1bc27cf10c9e04b84fbd2` — resolve approvals in the PR checkout, share the command walker, document behavior and add hook tests.
- `ef09f0f3ad5415928b4a6aae6fe75353c29a1630` — assert parser invocation count and use explicit `git -C` for origin lookup.

`merge-approval.py` used to pass the hook cwd to docket even for a named PR. It now resolves the flag or URL against GitHub origins of configured main checkouts (HTTPS, scp-style SSH and ssh://, optional .git). Missing/duplicate matches identify the config; missing/unreadable approvals identify the checkout. The exact approval predicate and implicit gh default remain unchanged.

Shared part, approved by t16s: `block-dangerous-shell.sh` passes the JSON payload to the existing inline Python, loads the merge callback only for enabled candidates, and dispatches decoded command words with shell-string context through the same shfmt walk as removal. No extra parse for a second policy. Nested shell programs and Bash-to-zsh fallback retain their own parses. No changes to removal rules or their tests. The old shlex scan mistook quoted arguments for commands.

## Probe evidence

Inert tool_input.command strings only. A = example/local (cwd), B = example/project, URL = https://github.com/example/project/pull/42. Scratch HOME, XDG config/runtime, actual Git repos, fake gh and docket reading fixture records. Allow = 0, refuse = 2. Before from pre-fix red run; after from final suite.

| Command / fixture | Before | After |
| --- | --- | --- |
| `gh pr merge 42 --merge --repo example/project`, B approved | refuse, no approval | allow |
| `gh pr merge URL`, B approved | refuse, no approval | allow |
| `gh pr merge URL`, B absent from config | refuse, no approval | refuse, no configured checkout + config path |
| `gh pr merge URL`, two B origins | refuse, no approval | refuse, multiple checkouts + config path |
| `gh pr merge URL`, B approval only in A | **allow** | refuse, checked B (also tested with flag) |
| `gh pr merge URL`, no approval or only #421 | refuse, no location | refuse, checked B |
| `gh pr merge 42`, A approved, only B configured | allow | allow |
| `docket new title --body 'Use gh pr merge 42 --repo example/project here'` | refuse, shell string | allow |
| `docket note dot-123 'Use gh pr merge 42 --repo example/project here'` | refuse, shell string | allow |
| `sh -c 'gh pr merge URL'`, B approved | refuse, shell string | refuse, shell string |

Also covered literal Markdown backticks, nested execution, multiple commands, eval, watch, ssh, parallel, env bash -lc and joined words. No actual merge attempted.

## Incident and recovery

First `git -C /home/rpmessner/dev/dotfiles-crossmerge commit -m 'fix(hooks): check executable merges in the PR checkout (dot-ufr)'` failed commit-msg CI. The first draft of my fixture ran `git init -q <scratch>` then `git -C <scratch> remote add origin <fake>` with inherited hook variables. GIT_DIR redirected init to the caller, changing shared core.bare and core.filemode from false to true. The remote add failed with `error: remote origin already exists.` in all 19 setups, unlike standalone CI. I checked git status, HEAD, remote, core.bare and worktree list, saw main marked (bare), notified t16s immediately and paused commits. Coordinator confirmed both changes, restored both false, verified HEAD and refs intact and authorized resumption. No remote added to the shared repo. I rechecked both values false after both successful commits.

Fix: all fixture subprocesses get an allowlist env without any inherited GIT_*; all Git invocations use explicit -C. Origin lookup strips GIT_* too. CommitHookIsolation sets GIT_DIR to a temporary bare repo, runs scratch setup and compares its config bytes, also requiring the scratch .git/config. A separate GIT_DIR sentinel stayed untouched. AGENTS.md records the gotcha.

Other hook tests inspected: test_block_file_write.py, test_branch_ticket.py, test_docket_owner.py and test_recorded_asks.py already allowlist env, test_lint_approval.py strips GIT_*. test_dangerous_shell.py passes inert texts to the hook, not scratch Git setup. No same flaw found; none changed.

## Review against requested base (in session)

- Standards: fixed critical scratch isolation issue above. Four scoped files only; config read-only; no new parser or dependency. No open findings.
- Spec: both ticket findings and duplicate/no-flag note covered. No owner-question command in merge guidance. No open findings.
- Risk: added invocation-count proof for shared walk (ordinary literal gh list plus combined merge/removal candidate = one shfmt call total). Frozen MasterComparison and removal suite unchanged and green. Bare-repo isolation and real commit-msg CI passed. No open findings. Declined to judge live owner data, real merges and arbitrary executable code outside the literal hook contract.

## Final gates

```
python3 -B -m unittest discover -s agents/claude-hooks
Ran 88 tests in 45.104s
OK
task ci:run
✅ All CI checks passed
```

Commit hooks also passed including gitleaks and CI. Post-commit MasterComparison + CommitHookIsolation: 2 tests OK. `git diff --check` clean. Main `docket check`: valid, no errors; pre-existing stale go warnings dot-oqs, dot-oj7, dot-s3c, dot-v8o, dot-w6t.

## Live guard false positives (not retried as combined commands)

```
BLOCKED: Run gh pr merge directly, not inside a shell string.
In the PR repository, run this command alone: gh pr merge <number> --merge --repo <owner/name>
Only the owner can approve this PR by selecting Approve on docket's Pull requests screen. Do not ask for approval.
Command: rg -n '41|frozen|shfmt|merge-approval.py|gh pr merge' agents/claude-hooks/test*; ls ../dotfiles/builds/dot-ieu; shfmt -ln bash --to-json <<< 'gh pr merge 42' | jq '.Stmts[0].Cmd | keys'; ls -l $(which shfmt); mise which shfmt; git status -sb

BLOCKED: Run gh pr merge separately without backticks.
In the PR repository, run this command alone: gh pr merge <number> --merge --repo <owner/name>
Only the owner can approve this PR by selecting Approve on docket's Pull requests screen. Do not ask for approval.
Command: python3 -B -m unittest agents/claude-hooks/test_merge_approval.py 2>&1 | grep '^Assertion'; rg -n 'merge-approval.py' agents scripts taskfiles; shfmt -ln bash --to-json <<< 'GH_REPO=test gh pr list; echo `date`' | jq '..|objects|select(.Type=="CallExpr" or .Type=="CmdSubst")|[keys,.Assigns[]?.Name.Value]'
```

## Try it

In this worktree, `python3 -B -m unittest agents/claude-hooks/test_merge_approval.py -v` exercises isolated hook inputs; expect 21 tests OK. No preview, browser or terminals started. No publication or ticket closure; coordinator owns both. Only pre-existing untracked `.pi/` remains. No implementation work outstanding.
