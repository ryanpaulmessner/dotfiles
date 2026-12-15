# dot-kqg — ready for coordinator review, hold for cutover

Branch `feat/dot-kqg-merge-guard-single-approval-record`, commit `96ec9c7ad69869ec6727bef3989021470637ef3c`. No push, PR, merge, install or scratch terminals. Pre-existing untracked `.pi/` left alone. Ticket in progress.

`agents/claude-hooks/merge-approval.py` now checks only `docket pull show URL --json` for approval in the unique configured checkout, with a five-second timeout and no inherited `GIT_*`. Removed approval question history and the guard's `gh pr view` read. Retained `gh repo view` solely to resolve a number without a repo flag (gh defaults can differ from origin); that path now also requires a unique configured checkout. Updated shell-hook tests and the three merge references.

## Evidence

Red first: the old guard returned 2 (`Could not read merge approvals`) for the valid five-key fixture. The same test passed after the change. Replayed inert PreToolUse JSON through the shell hook on the committed branch with scratch repositories, fake gh and fake docket. No GitHub calls.

Allowed (exit 0, empty stdout and stderr) with the pin below:

```json
{"version":1,"pull":"https://github.com/example/project/pull/42","head":"aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa","approved":true,"reason":"owner_approved"}
```

Actual stderr first lines (exit 2 each), respectively approved false, legacy nested verdict, approved head of 40 b's:

```text
BLOCKED: No approval on record for https://github.com/example/project/pull/42. Wait for owner approval of the current head.
BLOCKED: Unexpected approval response for https://github.com/example/project/pull/42. Check the installed docket version and PR URL.
BLOCKED: Wrong head pin for https://github.com/example/project/pull/42. Check the current head and retry with a fresh pin.
```

Each continued:

```text
Get the SHA: gh pr view <number> --repo <owner/name> --json headRefOid
In the PR repository, run this command alone: gh pr merge <number> --merge --repo <owner/name> --match-head-commit <sha>
Only the owner can approve this PR by selecting Approve on docket's Pull requests screen. Do not ask for approval.
Command: gh pr merge 42 --merge --repo example/project --match-head-commit aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa
```

## Review against 3cd6502af8006b1ba0ddb3fa896cdefcb47a3e86

- Standards: removed trailing whitespace before commit. Scratch Git setup uses a clean environment. No open blocking findings.
- Spec: fixed the implicit-target path that previously skipped checkout resolution. The literal pin validator guarantees 40 lowercase hex before equality. Tests cover strict types, duplicate/missing/extra keys, malformed and multiple documents, wrong values, lookup failures including silent failure despite valid stdout, timeout, missing docket, watch-only, pin and auto restrictions. No approval fallback. The existing run-alone instruction remains guidance, not a general ban on compound syntax: the existing shared-walk test allows an approved merge followed by echo. No parser changes.
- Risk: old and new wire formats are incompatible by design. The nested fixture refused even with approval true. No persistence or shared config writes. Real cutover remains unverified.

## Final gates

- `python3 -B -m unittest discover -s agents/claude-hooks`: `Ran 115 tests in 72.924s` / `OK`.
- `task ci:run` via lefthook commit-msg: `✅ All CI checks passed` (13.63s). Gitleaks, formatting, conventional commit and `docket check` passed. `git diff --check` clean.

## Remaining

Coordinate with dot-inp before publication. Hold merge until docket-of9 is installed: switching this guard first blocks every old-shaped response. Preserve the approved branch head unchanged across the writer switch and use the existing approval under the old guard as coordinated. Keep merges paused until the docket coordinator confirms zero mismatches in verify-merge. Neither the real new docket command nor a real merge was tested. Acceptance box four belongs to that coordinator.
