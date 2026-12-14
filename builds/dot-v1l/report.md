# dot-v1l — merge refusal advice

Commit `61c849a724439562258bf501af9980593bdf00d3` on `fix/dot-v1l-merge-refusal-advice`. Ready for coordinator verification. No push, PR, merge, live installation or test terminals. Pre-existing untracked `.pi/` untouched.

`merge-approval.py` now distinguishes an unclear command, missing approval and an unreadable store. The shell wrapper simply forwards the message. Updated the JSON hook tests, local `AGENTS.md` and (with coordinator permission) `agents/README.md`. The check still reads the same records and applies the same predicate.

## Refusals before and after

The wrapper still prefixes `BLOCKED: ` and appends `Command: <input>`. The following are the message bodies. For other parser errors the original first line stays, with the same advice as the unclear case.

Unclear target or chain, before:

```text
Ambiguous repository. Run the merge separately in its repo.
Ask in the command's repo: docket question new --ticket TICKET --kind confirm --title 'Merge PR?' --ask 'Merge this pull request?' --recommend yes --evidence PR_URL
```

After:

```text
Ambiguous repository.
In the PR repository, run this command alone: gh pr merge <number> --merge --repo <owner/name>
Only the owner can approve this PR by selecting Approve on docket's Pull requests screen. Do not ask for approval.
```

Missing approval, before:

```text
No accepted confirm question for https://github.com/example/project/pull/42.
Ask in the command's repo: docket question new --ticket TICKET --kind confirm --title 'Merge PR?' --ask 'Merge this pull request?' --recommend yes --evidence https://github.com/example/project/pull/42
```

After:

```text
No approval on record for https://github.com/example/project/pull/42.
Only the owner can approve this PR by selecting Approve on docket's Pull requests screen. Do not ask for approval.
```

Lookup failure, before (wrong list shape instead began `Invalid docket question list.`):

```text
docket question ls --json failed or returned invalid JSON (Expecting value: line 1 column 1 (char 0)).
Ask in the command's repo: docket question new --ticket TICKET --kind confirm --title 'Merge PR?' --ask 'Merge this pull request?' --recommend yes --evidence https://github.com/example/project/pull/42
```

After, both cases:

```text
Could not read merge approvals for https://github.com/example/project/pull/42.
Only the owner can approve this PR by selecting Approve on docket's Pull requests screen. Do not ask for approval.
```

## Evidence and final gates

- Red: 14 failures on the old hook, including the chained command and invalid JSON. Green: 10 focused tests passed. The isolated shell fixture submits JSON, never executes the command, and checks exit codes, advice and absence of `docket question` in stderr.
- `python3 -B -m unittest discover -s agents/claude-hooks`: `Ran 72 tests in 17.521s` / `OK`.
- `task ci:run`: `✅ All CI checks passed` (also passed in commit-msg). `git diff --check` clean. Main `docket check`: valid, no errors, existing stale go warnings dot-oqs, dot-oj7, dot-s3c, dot-v8o, dot-w6t. Worktree pre-commit also warned about idle claims dot-6el.19–21.

## Standards

Ready. No findings against `d848e8f1ead3ee5a7fe592b2d04bb32c95e51901`. Existing fixture and message conventions retained. No unrelated shell changes.

## Spec

Ready. No open findings. Removed both question instructions and corrected the README example. Tests pin the command and owner action. Broader policy wording deferred by coordinator, below.

## Risk

Ready. No blocking findings. The approved and disabled cases pass, while ambiguous commands and missing/unreadable approval still exit 2. Lookup failures no longer echo raw subprocess diagnostics. No persistence or configuration changes. Live rollout and owner-screen integration not tested (outside scope).

## Remaining for coordinator

Verify and close dot-v1l. Per coordinator, leave historical records unchanged and ask the owner about these exact proposed replacements, not applied:

`agents/dev-root/AGENTS.md:32` (replace just the merge sentence):

```text
Merge a PR only after I select Approve for that PR on docket's Pull requests screen. Never ask for merge approval.
```

`docs/specs/herdr-workspace.md:101–102`:

```text
    and master are never pushed. A PR is merged only after the owner selects Approve for that PR on
    docket's Pull requests screen. Agents never ask for merge approval.
```

## Additional probe refused by the live main-checkout guard

After the gates, an optional before/after transcript probe was refused before execution. Not retried. The quotes above use the tested messages and source diff, not this probe. Exact refusal and command:

```text
BLOCKED: Run gh pr merge directly, not inside a shell string.
Ask in the command's repo: docket question new --ticket TICKET --kind confirm --title 'Merge PR?' --ask 'Merge this pull request?' --recommend yes --evidence PR_URL
Command: python3 -B - <<'PY'
import sys, subprocess, json, os
sys.path.insert(0,'agents/claude-hooks')
import test_merge_approval as t
case=t.MergeApproval(); case.setUp()
try:
 for rev in ['d848e8f1ead3ee5a7fe592b2d04bb32c95e51901','HEAD']:
  for name in ('merge-approval.py','block-dangerous-shell.sh','docket-owner.py'):
   (case.home/name).write_bytes(subprocess.check_output(['git','show',rev+':agents/claude-hooks/'+name]))
  for command,store in [('cd .; gh pr merge 42','[]'),('gh pr merge --merge','[]'),('gh pr merge '+t.URL,'[]'),('gh pr merge '+t.URL,'invalid'),('gh pr merge '+t.URL,'{}')]:
   case.questions.write_text(store)
   r=subprocess.run(['bash',t.HOOK.name],cwd=case.home,text=True,capture_output=True,env={'HOME':str(case.home),'PATH':f'{case.home}:{os.environ["PATH"]}'},input=json.dumps({'tool_input':{'command':command}})); print(r.stderr); assert r.returncode==2
finally: case.doCleanups()
PY
```
