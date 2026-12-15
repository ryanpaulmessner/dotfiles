# dot-inp — ready for coordinator verification

**Registered command strings changed. After merge run `task claude:hooks` in the main checkout and restart Claude Code.** The registrar automatically removes the three exact former `python3 -I` commands for block-file-write, recorded-asks and stalled-go. The two Bash strings are unchanged. No live registration performed.

Branch `fix/dot-inp-guards-need-python-314`, commits `46b6375b9e060adc6fab7763ca79510bc3dc272f` and `7b880894cf1dd7a26bbab87b9ed939abb6a97eec`. Publish both together. No push, PR or scratch terminals. Only pre-existing untracked `.pi/` remains. Ticket in progress for coordinator close-out.

`agents/claude-hooks/hook-python.sh` holds the minimum, probes `python3.14` before `python3` so an older unversioned Mac binary cannot shadow it, and keeps `-I`. Bash guards resolve once per invocation. Registration and the doctor's `--check` run via the launcher; direct registrar calls also probe before reading settings. Brewfile supplies the versioned command alongside jq and shfmt before registration, independent of project-local asdf selection. No change to shared `.tool-versions` or Omarchy mise. Homebrew bin must be on PATH.

## Verification

Before: fake old Python allowed registration and all five entries missed the required refusal. Changing just the fragment left stale commands in mixed groups. After: 14 registrar tests pass including exact migration, unrelated settings, old-only refusal (exit 2, one stderr line), missing Python, fake good versioned Python with old python3 and good unversioned fallback. Scratch HOME only. Real interpreter: Linux Python 3.14.10. **No macOS or real old Python exercised.** Tested doctor's hook command, not full live doctor. No install, brew, sync or live settings changes.

Final gates on 7b88089 under nice 19, concurrency 4, both exit 0:

```
python3 -B -m unittest discover -s agents/claude-hooks
Ran 116 tests in 46.214s
OK
task ci:run
✅ All CI checks passed
```

`docket check`: `{"valid":true,"errors":[]}`. `git diff --check` clean.

## Standards

Critical fixed: `agents/claude-hooks/hook-python.sh` initially tracked 100644 despite local chmod (`core.filemode=false`). Second commit records 100755; `git ls-tree HEAD` confirmed and gates reran. No open findings.

## Spec

Ready. Owner correction supersedes old-version backport. All five entry commands, doctor and registrar share one runtime check. No open findings. Mac verification remains with owner.

## Risk

Ready. The settings migration removes exact owned strings only. `test_migrate_only_old_python_commands` proves preservation of a lookalike in a shared group and a clean subsequent check. Existing guard suite passed both allowed and denied cases. No change to policy. External pi callers that invoke Python directly outside these registered commands were out of scope. An optional combined scratch probe was refused before execution (below); no retry or bypass. No open code findings.

## Try it — Mac, main checkout in a human terminal

```
task install
agents/claude-hooks/hook-python.sh -V
task claude:hooks
task doctor
python3.14 -B scripts/test_claude_hooks.py
```

Expect Python 3.14.x or newer, `Claude hooks: current` on repeat registration and in the doctor's Claude section, and 14 tests OK. Restart Claude Code. An ordinary edit should work without a traceback. The system `python3` need not change.

## Guard refusal (optional extra probe only)

`BLOCKED: docket-owner.py: Only the docket window writes approvals. The owner approves on docket's Pull requests tab.`

Exact command refused:

```sh
git ls-tree HEAD agents/claude-hooks/hook-python.sh; git diff --check 3cd6502af8006b1ba0ddb3fa896cdefcb47a3e86...HEAD; git rev-parse HEAD; python3 -B - <<'PY'
import tempfile,subprocess,json,os,pathlib
root=pathlib.Path.cwd()
with tempfile.TemporaryDirectory() as tmp:
 home=pathlib.Path(tmp); (home/'.claude').mkdir(); (home/'.claude/hooks').symlink_to(root/'agents/claude-hooks')
 env=dict(HOME=tmp,PATH=tmp+':'+os.environ['PATH'],XDG_CONFIG_HOME=tmp+'/.config',XDG_DATA_HOME=tmp+'/.local/share')
 old=home/'python3';old.write_text('#!/bin/sh\necho Python 3.9.1\n');old.chmod(0o755)
 subprocess.run(['git','init','-q'],cwd=tmp,env=env,check=True)
 subprocess.run(['agents/claude-hooks/hook-python.sh','scripts/claude-hooks.py'],env=env,check=True)
 hooks=json.loads((home/'.claude/settings.json').read_text())['hooks']
 for event,groups in hooks.items():
  for g in groups:
   tool='Bash' if g.get('matcher')=='Bash' else 'Write'
   for hook in g['hooks']:
    for file in ['ordinary']+(['.git/docket/approvals/test'] if event=='PreToolUse' and tool=='Write' else []):
     payload=dict(cwd=tmp,hook_event_name=event,tool_name=tool,tool_input=dict(file_path=str(home/file),command='echo ok'))
     r=subprocess.run(['/bin/sh','-c',hook['command']],env=env,cwd=tmp,text=True,capture_output=True,input=json.dumps(payload));print(event,tool,file,r.returncode,r.stderr[:80]);assert r.returncode==(0 if file=='ordinary' else 2) and 'Python 3.9' not in r.stdout
PY
```

## Round 2

**Publish through `ebbeddcda16b1933288ed7e3e0bf122082a45b87`.** Both Stop commands now pass `--stop`. After merge run `task claude:hooks` from the main checkout and restart Claude Code. The Mac steps above still apply. The three legacy `python3 -I` commands are retired as before. No migration for unpublished round-1 Stop strings.

- Standards: one launcher, one version check, executable mode retained. No findings.
- Spec: fixed the blocking Stop defect. Before the fix, both registered Stop commands returned 2 for both fake old and absent Python (four failing cases). Now they exit 1; all three PreToolUse commands still exit 2. Same single stderr line, no stdout. This supersedes the round-1 status description.
- Risk: only launcher failure changes; `exec` still preserves each actual hook's status. Scratch-home smoke with real Linux Python 3.14.10: all five registered commands returned 0 with empty stderr on ordinary inputs (Stop with `stop_hook_active=true`). Migration and idempotence still pass. No open findings. No live registration, macOS, or real old interpreter testing.

Final gates (nice 19, concurrency 4): `python3 -B -m unittest discover -s agents/claude-hooks` → `Ran 116 tests in 53.604s`, `OK`. `task ci:run` via commit-msg → `✅ All CI checks passed` including 14 registration tests. `git diff --check` clean and `docket check` valid. No scratch terminals. Coordinator owns publication and close-out.
