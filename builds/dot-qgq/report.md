# dot-qgq — destination-only file guard

Commit `16eb25c80847c8454b84e930abf80b4ee8fb5060` on `fix/dot-qgq-file-edit-destination-only`. No push. Only docket-owner.py and test_docket_owner.py changed. Not live yet. Please forward the pi change to **t75** and the Claude change to **dot-hal**. Deploy the helper first: missing `file_write` fails closed.

## Reproduction and verification

Ran the real skills `python3 -I check-file.py <worktree docket-owner.py>` with JSON `{path, text, cwd}` and disposable HOME, config, Git repos and linked checkout. Both reported edits to `skills/tickets/SKILL.md` exited 1 with `Docket: ask the owner through a docket question.` The trigger is `/tickets/` plus the word `go` (including `--clean-go`), not `--owner`: `go` alone failed, `--owner` alone passed. The old synthetic printf is indistinguishable from shell input without changing shell behavior.

Ran both actual adapter sources with the replacements below in memory, not on disk: **pi 9/9, Claude 9/9**. Crossed `docket check --clean-go --owner`, the full ticket description line and empty text with the skill (allow), `questions/q.md` and active config (refuse). Direct subprocess regressions cover protected stores including migrated, linked steps, scratch, nested source folders, symlink aliases both ways and a resolution loop. Existing shell invocation tests still refuse `docket check --clean-go --owner`.

## Exact adapter edits

Skills `pi/house-guard/check-file.py`: replace from `writes =` up to but not including `except` with:

```python
file_write = runpy.run_path(sys.argv[1])["file_write"]
request = json.load(sys.stdin)
try:
    file_write(Path(request["path"]), Path(request["cwd"]))
```

Keep the exception handler and `print("allow")`. No index.ts wire change required; text can be omitted later. Update the stale module docstring. Keep both repro payloads as skills integration tests.

Claude `block-file-write.py`: replace the loader line inside `check` with:

```python
    file_write = runpy.run_path(str(Path(__file__).with_name('docket-owner.py')))['file_write']
```

Keep path extraction/validation through `path = cwd / Path(raw).expanduser()`. Replace everything after that in `check` (comment, text join and loop) with:

```python
    file_write(path, cwd)
```

## Review against 9e5562cee904565bfe6c3795ac55d98117b309e6

- Standards: fixed shared fixture contamination (test symlink left at steps/s caused 11 shell subtest failures; cleanup now registered). No existing tests modified. No open findings.
- Spec: fixed outward-pointing record symlink allowed by resolved-only checkout lookup. Both lexical and resolved destinations checked. File tools lose the legacy ticket `go` front-matter/content check, including real legacy edits, and incidental shell-token matches in prose. No new ticket path rule needed: current marks live in the protected go store. Config truncation and number-only writes remain blocked unconditionally by path. Shell `writes(words, cwd)` behavior unchanged.
- Risk: additive API, no persistent data or config changes. Old callers still reproduce until switched; do not special-case printf. Tested Python 3.14.10; file resolution uses `os.path.ALLOW_MISSING`, so confirm that constant on older deployment interpreters. Existing shell symlink behavior is outside scope: a steps file linking out to scratch was not treated as a protected shell target in the fixture above; consider separate follow-up. No open critical/important findings for the new API.

## Final gates

- `python3 -B -m unittest discover -s agents/claude-hooks`: Ran 64 tests in 18.062s, OK.
- `task ci:run`: ✅ All CI checks passed. Passed again in commit-msg. Pre-commit formatting, gitleaks and docket check passed. Docket warnings: five stale closed-ticket go marks and dot-6el.19 claimed with nothing running.
- `git diff --check` clean. Pre-existing untracked `.pi/` untouched. No terminals launched. Coordinator owns integration, publication and closure.
