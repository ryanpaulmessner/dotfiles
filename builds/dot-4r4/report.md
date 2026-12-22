# dot-4r4 build report

Commit `cc347ebaf76d272dfa08c537091566919312493b` (`fix/dot-4r4-read-only-scripts`), based on `50cdb466f592a9887253cefbb2a2845f1e581807`. `git status --short` was empty after the final gates. No push or PR.

## Changed

- `agents/claude-hooks/docket-owner.py`: recognize a narrow read-only Python AST before looking for write destinations. The supported cases are plain data filters over dictionaries, JSON from a recognized read-only docket pipe, and JSON from `open` with a default or literal read mode. A record-name string in one of these filters is not a write operand. Unrecognized syntax still takes the existing destination checks; shell redirects are checked separately.
- `agents/claude-hooks/test_dangerous_shell.py`: send PreToolUse Bash events to the real hook in a disposable Git checkout containing `questions/` and `steps/`. Cover all three reads, protected writes, unknown modes and calls, `exec`/`eval` in record-related scripts, and a shell redirect from an otherwise read-only script.

## Evidence

- RED: `PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s agents/claude-hooks -p test_dangerous_shell.py -k InlinePythonRecords -v` gave exactly three failures on the baseline. Each read returned `2` with `BLOCKED: Owner action or unclear target`; the refusal cases passed. The baseline full dangerous-shell suite had only those same three failures (35 tests), and `test_git_limits.py` passed all 12 tests.
- GREEN: the same focused command on the finished change ran 5 tests, `OK`. The commit hook also ran the dangerous-shell, docket-owner, and house-guard checks and printed `All CI checks passed`. `docket check` in the main checkout returned `valid: true`.

## Review

- **Standards — Ready.** Compared `50cdb466f592a9887253cefbb2a2845f1e581807...HEAD`. The allowlist is local to Python destination analysis; literal read modes are shared with the existing target detector. The tests exercise the hook rather than the AST helper. No Critical or Important findings.
- **Spec — Ready.** Verified the three reads and expected refusals at the CLI seam. No change to non-Python interpreter handling. Broader Python support is out of scope. No open findings.
- **Risk — Ready.** The safety fact is that the fast path does not exempt protected output: the same hook permits the filter alone and refuses that filter with a redirect into `steps/` (level 4, executable CLI evidence). The negative cases also confirm fallback for writes, unknown modes, and dynamic calls in record-related scripts. This was not a test of arbitrary Python sandboxing. No open findings.

## Final gates

Ran once in Herdr terminal `t4m7` (exited 0; no interactive test sessions started). From the main checkout, `closeout.py` ran both commands in the worktree on the committed HEAD:

```sh
python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate dot-4r4 \
  --gate 'nice -n 19 task --concurrency 4 ci:hooks' \
  --gate 'nice -n 19 task --concurrency 4 ci:run'
```

```text
check_gate dot-4r4: ok
gates fix/dot-4r4-read-only-scripts: ok
```

`builds/dot-4r4/gates.json` records exit 0 for each command, in order, pinned to `cc347ebaf76d272dfa08c537091566919312493b`. No browser checks or live settings changes. Remaining: coordinator close-out and publication.
