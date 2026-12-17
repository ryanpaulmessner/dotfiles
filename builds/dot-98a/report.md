# dot-98a — scoped coordinators

`feat/dot-98a-scoped-coordinators` at `594ca8b0af10fc7f7fc1958dbcef57293030f8e1`.

- `6e9b2e64143999d324d339cc048bbef6eb03f329` adds scope to the cached identity, compares same-checkout coordinator peers by scope, refuses scoped merges in the role check before approval lookup, and updates tests and AGENTS.md. No change to approval or pin logic.
- `594ca8b0af10fc7f7fc1958dbcef57293030f8e1` distinguishes merge option values from help requests.

## Evidence

Before the change, all four different-scope cases reported conflict, seven malformed scopes conferred coordinator identity, and scoped merges with a repo peer gave the generic conflict message. Afterward, the shell fixture recorded zero gh/docket calls for scoped merges, even with an approved pin. The repo coordinator passed with approval at that pin. Both passed the coordinator-only command list except for the scoped merge.

Actual identities from the same scratch checkout, with each session seeing the other:

```text
Identity(role='coordinator', root=PosixPath('/tmp/tmpnefdu8is/local'), scope='A')
Identity(role='coordinator', root=PosixPath('/tmp/tmpnefdu8is/local'), scope=None)
```

Actual shell hook stderr (inert JSON input, both exit 2), scoped then repo without approval:

```text
BLOCKED: Only the repo coordinator merges. Hand the approved pull request to it with a docket note.
Command: gh pr merge 42 --merge --repo example/project --match-head-commit aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa

BLOCKED: No approval on record for https://github.com/example/project/pull/42. Wait for owner approval of the current head.
Get the SHA: gh pr view <number> --repo <owner/name> --json headRefOid
In the PR repository, run this command alone: gh pr merge <number> --merge --repo <owner/name> --match-head-commit <sha>
Only the owner can approve this PR by selecting Approve on docket's Pull requests screen. Do not ask for approval.
Command: gh pr merge 42 --merge --repo example/project --match-head-commit aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa
```

Cost: no extra process when alone. One additional `hc get` per other live local coordinator in the same checkout until conflict, once per shell invocation. The recording fixture saw one self get, one role ls and one peer get even for edit followed by merge. No new Herdr calls for ordinary commands.

## Review notes

Reviewed against `6cba8361cd44b608eac91d96552a7c45cdfa9018` in this session.

- Standards: no open findings. Scope validation stays at the Herdr boundary; no registration, config or persistent record changes.
- Spec: fixed an important gap in `role_commands.py`: `--subject --help` was treated as help and the approved fixture returned 0 instead of 2. Now refused; actual merge help still skips Herdr. No open findings.
- Risk: the identity tuple grew. Both direct callers migrated; a probe asserted `stop_identity` still returned the original role/root pair for both sessions. Both Stop suites passed. Unreadable peer labels fail closed, so a failed peer read may temporarily prevent coordinator actions. No open fixes.

## Final gates

- `nice -n 19 task -C 4 ci:hooks`: `Ran 186 tests in 127.055s` / `OK`.
- `nice -n 19 task -C 4 ci:run`: `✅ All CI checks passed`.
- `git diff --check` clean; only the pre-existing untracked `.pi/jev-lens.log` remains. Commit hooks passed, with unrelated docket warnings for dot-36z and dot-hew.

No remaining build work. No real terminals started, no deployment, real approval, network merge or live Herdr concurrency test. Verification used stand-ins and the worktree hook. No fresh agent documentation lookup trials; the brief excludes starting real terminals except reporting. Global routing policy and per-scope Stop queues remain outside this change. Publication and the next live approved merge are coordinator follow-up.
