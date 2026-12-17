# dot-hew

Only a live, unique owner-chat holder in its own main checkout can pass `--owner-request` to docket. The shared shell walk checks arguments on any verb, not the guard inventory. Existing owner actions stay restricted. AGENTS.md documents the rule.

Branch `feat/dot-hew-owner-request-chat-only`:
- f9a55633629f74b5ad30ceed1ac599a68f82d6eb — role check, message data, tests and docs
- 3b3e5a3428dc2bb7872e27cd6ae8335c86d362b9 — nested expansions and writer operands

## Evidence

Real worktree shell hook, inert PreToolUse JSON, disposable Git checkouts, stand-in `hc` and inventory. Actual stderr for coordinator (exit 2):

```text
BLOCKED: Only the owner's chat session can file an owner request. File the ticket normally with docket new.
Command: docket new title --owner-request 'text'
```

Build with ticket label (exit 2):

```text
BLOCKED: Only the owner's chat session can file an owner request. File the ticket normally with docket new.
Command: docket new title --owner-request 'text'
```

Owner-chat, same command: exit 0, empty stderr and stdout. No ticket was filed.

Red: all new identity and wrapper denials returned 0 before implementation. A malformed quote was already refused (older guard message); existing owner flags already blocked. Literal request text containing a quoted command was wrongly blocked before the fix. Green: coordinator, global coordinator, ticket, scratch, unlabelled, outside Herdr (no hc calls), other checkout, linked worktree, duplicate chat, failed and timed-out get all refused. Chat passed, including the spec's expanded body. `--owner`, `--ryan` and inventory-supplied `--principal` stayed blocked.

Forms: separate and attached values, before/after title, `new` and `show`, quote-split name, standalone quoted flag after `--body`, `command`, `env A=b`, absolute path, `bash -c`, `$()`, `&&`, `;`, variable-held flags, parameter expansion, substitution argument, `"$@"`, `xargs docket`, outer expansion inside `bash -c`. Note, body, reason, quoted heredoc and request prose remained data. No known open form from the requested matrix.

Pi: yes, configured `pi/house-guard/index.ts` calls `block-dangerous-shell.sh` with PreToolUse JSON after its independent destination check. Verified by reading wiring, not a live rollout. Cost: one substring search on already-normalized command text on the ordinary fast path, no new subprocess or Herdr call there. Candidates use the shared shfmt walk, an additional JSON pass for message spans, and a cached identity per invocation when needed. Outside Herdr no hc call. No timing benchmark.

Final gates: `nice -n 19 task -C 4 ci:hooks` → Ran 180 tests in 86.163s, OK. `nice -n 19 task -C 4 ci:run` → All CI checks passed. Commit hooks passed twice. Main checkout `docket check` → `{"valid":true,"errors":[]}`. `git diff --check` clean. Tracked worktree clean; pre-existing untracked `.pi/jev-lens.log` left alone per coordinator. No child terminals started.

## Review notes

Reviewed against b21502faebe4d900b985f63f4cac82981b75d58a.
- Standards: reused the identity snapshot, shell parser and disposable checkout fixture. No registration or inventory changes. No open important findings.
- Spec: replay exposed lost expansion markers when reparsing shell strings. Fixed in `parse` and regression-tested, then replayed successfully for all three roles.
- Risk: initial message masking could hide a protected writer operand under `env`. Reproduced with inert JSON, restricted masking to docket after recognized prefixes and added a regression. Both gates rerun. No persistence, wire format, public API or concurrency changes.
- Limits: as specified, expansions with no `owner-request` text remain outside this check. The guard cannot establish the quote's authenticity or inspect arbitrary external programs. No real owner-request invocation, installation, live hook replay, or Docket-side verification. Coordinator owns publication and post-merge live replay.

## Refused probe

The live destination guard rejected this inline probe with `BLOCKED: docket-owner.py: Only the docket window writes approvals. The owner approves on docket's Pull requests tab.` Coordinator approved a throwaway file-based replay; removed after use. Exact refused command:

```sh
cd agents/claude-hooks && python3 -B - <<'PY'
from test_roles import RoleFixture,session,HOOK,json,subprocess
f=RoleFixture(); f.setUp()
for labels in (dict(role='coordinator'),dict(ticket='demo-1'),dict(role='owner-chat')):
 session(f.home,f.repo,f.env,**labels)
 for cmd in ["docket new title --owner-request 'text'",'flags=--owner-request; bash -c "docket new title $flags"',"docket new title --owner-request 'Please run $(docket go demo-1 --owner)'", "docket new title --owner-request 'see .git/docket/approvals'", "docket new title --body 'use --owner-request' $flags"]:
  r=subprocess.run([HOOK],cwd=f.repo,env=f.env,text=True,capture_output=True,input=json.dumps(dict(cwd=str(f.repo),tool_input=dict(command=cmd))))
  print(labels,r.returncode,repr(r.stderr),cmd if not r.stderr else '')
f.doCleanups()
PY
```
