# dot-9tp — review round 1

Commit `ca98aadcdb361283867b476e3973f583d405bc12` on `fix/dot-9tp-guard-write-destinations`, following `485270d`. No push, PR, merge, or live hook changes.

## Reproduction and fix

The first pass treated unrecognized calls as harmless and missed heredocs piped to an interpreter. Before changing the hook, the two new owner test methods showed 12 failing refusal subcases on `485270d`, including all four review patterns. Additional red cases covered `os.system`, command-string `subprocess.run`, and an alias named `write`.

| Input | Now |
| --- | --- |
| `cat <<'EOF' \| python3` with a record write | Refused; the interpreter receives the body for the same AST check as direct heredocs. A piped report writing `out` passes. |
| `copytree`, `copy2`, `symlink_to`, `rmtree`, `makedirs`, `truncate`, `rmdir`, aliased open, keyword arguments | Unknown calls check literal arguments and receivers including `Path(...)` and literal argv sequences. A harmless earlier write does not excuse later calls. |
| `subprocess.run(['touch', 'questions/q.md'])` | Refused by the literal operand check. |
| `os.system('touch questions/q.md')`, `subprocess.run('touch steps/s', shell=True)` | Refused with the undetermined-destination message. Command strings are not treated as literal filenames. |
| Report prose, `print`, read-only opens, `read_text`, `exists`, literal string methods | Allowed in paired tests. Nested calls are checked independently, without treating a read's inputs as its result. |

This is still a syntactic guard, not runtime data-flow analysis. Unknown calls taking a protected literal may be refused even when they only read. The checks do not infer arbitrary variable values, resolve shadowed built-ins, or interpret general pipelines.

## Gates

- `python3 -B -m unittest discover -s agents/claude-hooks`: 62 tests in 15.078s, OK. Existing owner tests unchanged. Added two methods and extra diagnostic cases.
- `git diff --check` clean. `docket check` valid, five existing stale go warnings. No tracked changes remaining; pre-existing `.pi/` untracked.
- Commit hooks passed. Commit-time CI printed a stray `Error in command line:` without detail but exited 0; standalone `task ci:run` passed before and after commit without that line. Post-commit tail:

```text
Ran 14 tests in 5.656s
OK
Ran 23 tests in 6.591s
OK
✅ All CI checks passed
```

## Lesson for coordinator recording

Check built in `agents/claude-hooks/test_docket_owner.py`: block `f=open; f('questions/q.md','w')` and the piped record write, pass `f.write('questions/q.md')` and the piped report. The original positive cases proved the listed calls worked but not that unlisted writers stayed blocked. Build sessions do not create tickets in this worktree.