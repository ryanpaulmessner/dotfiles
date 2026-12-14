# dot-6el.22

Commit `b2ed7b61705ea5d7d3f704712d35fe5ad40b1128` adds only `questions/**` and `steps/**` to `.typos.toml` with a comment explaining the verbatim answers and hex ids. No record edits. No test terminals started. Ticket in progress; publication and closure remain with the coordinator.

## Evidence

From the main checkout, with `cfg` pointing to the worktree `.typos.toml`, typos-cli 1.51.1: `typos --config "$cfg" --format brief questions steps notes`.

Red (exit 2):

```text
questions/dot-q-e9057c4ffdb1ef8a.md:21:126: error: `encyrpted` should be `encrypted`
questions/dot-q-e9057c4ffdb1ef8a.md:21:157: error: `thse` should be `the`, `these`, `this`, `those`
questions/dot-q-e9057c4ffdb1ef8a.md:31:172: error: `encyrpted` should be `encrypted`
questions/dot-q-e9057c4ffdb1ef8a.md:31:203: error: `thse` should be `the`, `these`, `this`, `those`
error: `ba` should be `by`, `be`
steps/dot-s-0f10bc7b24afc8ba.json:2:30: error: `ba` should be `by`, `be`
```

Green (same command, exit 0): no output. Whole main checkout `typos --config "$cfg" --format brief .` also exited 0 with no output. No other spelling failures in unpublished records.

## Review against 16e10d002aed2370fd4f0031a2f3f53bd8bf986e

### Standards

Ready. Existing glob and comment style, no machine details or word-level suppressions. Nothing declined.

### Spec

Ready. Both directories skipped. Left ticket and build exclusions unchanged per brief; declined the superseded acceptance line.

### Risk

Ready. `typos --config "$cfg" --files . | cut -d/ -f2 | sort | uniq -c | grep -E 'notes|steps|questions'` printed only `3 notes`, matching all three notes on disk. No questions or steps listed. An optional broader file-set comparison was blocked, not retried (below).

Standards 0, Spec 0, Risk 0. No findings fixed or open.

## Final gate

Worktree `task ci:run` exited 0, repeated by commit-msg hook. Eight suites (8, 7, 7, 3, 8, 16, 14, 23 tests), all OK. Final line:

```text
✅ All CI checks passed
```

Main `docket check`: valid, no errors; stale go warnings on dot-oqs, dot-oj7, dot-s3c, dot-v8o and dot-w6t. Worktree hook additionally warned `dot-6el.19: claimed, nothing running`. Full CI ran in the worktree, not main; re-run there after integration.

## Optional probe refusal

```text
BLOCKED: Owner action or unclear target: ask the owner through a docket question.
Command: cd ../dotfiles && python3 - <<'PY'
import subprocess as sp,collections
from pathlib import Path
cfg=Path('../dotfiles-spellrecords/.typos.toml')
assert Path('.typos.toml').read_bytes()==sp.check_output(['git','-C',str(cfg.parent),'show','16e10d002aed2370fd4f0031a2f3f53bd8bf986e:.typos.toml'])
def files(c): return set(sp.check_output(['typos','--config',str(c),'--files','.'],text=True).splitlines())
a,b=files('.typos.toml'),files(cfg)
print('removed',collections.Counter(Path(x).parts[0] for x in a-b),'added',len(b-a),'notes retained',len([x for x in b if x.startswith('./notes/')]))
assert a-b=={x for x in a if x.startswith(('./questions/','./steps/'))} and not b-a
PY
```
