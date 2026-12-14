# dot-9tp — guard write destinations

Branch `fix/dot-9tp-guard-write-destinations`, base `7fa905d1d7ea3aa2ff307075f6bbdf17e237d0ac`.

- `96a3b84ec265cec061ba3a7e950af342930e04d9` supplied ticket
- `485270dc37ac5e4be6375125b9c407c15c1f6c94` hook and paired regression tests

## Reproduction

`python3 agents/claude-hooks/test_docket_owner.py DocketOwner.test_report` submitted a quoted Python heredoc through `block-dangerous-shell.sh` in a disposable configured Git repo. `Path('builds/demo/report.md').write_text('questions/x.md and tickets/y.md; docket go --owner')` returned 2, `Owner action or unclear target`, before the fix. It now returns 0. The command is inert hook input, not executed.

## Destination rules

| Form | What counts |
| --- | --- |
| Python `-c` and heredocs | Parse source with `ast`, never execute it. Ignore report content and read-only opens. Quoted heredocs keep Markdown backticks literal. |
| `open` | File operand for write, append, exclusive, update or uncertain mode; positional and keyword arguments. |
| `Path` | Receiver of `write_text`, `write_bytes`, `touch`, `mkdir`, `unlink`, writable `open`; both paths of `rename` and `replace`. |
| `os` / `shutil` | Removal operand, both sides of rename/move, destination only of copy/copyfile. |
| Unknown target, unparseable Python, or unsupported inline language (Ruby, Perl, Node) | Refuse when the script names a protected location. Otherwise allow. The wrapper maps status 3 to actionable advice and still exits 2. |
| Shell and Pi file tools | Existing shell operand rules and `writes(words, cwd)` interface retained. Top-level `steps/` now follows `questions/`; nested source directories are not records. |

Still refused: real record writes in configured repos and linked worktrees, unknown repo targets for record writes, go/hold/build-limit/migrated stores, script writes to the active config, legacy ticket go changes and owner actions. Real refusals retain the old wording. Unknown scripts say: “The guard could not tell where this script writes. Write the file with the file tool or split the command so the destination is a literal path.”

## Standards

Reviewed against the base and local hook rules. No outstanding findings. The coordinator approved the minimal wrapper change and `test_dangerous_shell.py` coverage. No changes to live links, other repos' source, or owner state. Only pre-existing `.pi/` is untracked.

## Spec

Red before green on the evidence case, missing real-write coverage and new diagnostic. Existing tests unchanged. Added pairs for report vs record, reads vs writes, scratch vs configured, quoted vs expanding heredocs, source folders vs steps, and exact wrapper stderr. No outstanding acceptance gaps found.

## Risk

Pi's actual `check-file.py` against the worktree guard and disposable fixture returned `builds/demo/report.md 0 allow`, `questions/demo 1`, `steps/demo 1`, `src/steps/demo 0 allow`. The guard remains a literal-command check, not a sandbox: arbitrary programs, aliases, runtime-computed paths without protected names and general shell grammar are outside this review. Non-Python snippets naming records can still be refused conservatively. Not deployed or tried against live owner data.

## Gates

- `python3 -B -m unittest discover -s agents/claude-hooks`: Ran 60 tests in 19.111s, OK.
- `git diff --check`: clean. `docket check`: valid, no errors, five pre-existing stale go warnings (dot-oqs, dot-oj7, dot-s3c, dot-v8o, dot-w6t).
- `task ci:run` and both commits' hooks passed. Final commit gate tail:

```text
Ran 23 tests in 6.510s
OK
✅ All CI checks passed
✔️ conventional commits (0.03 seconds)
✔️ ci (6.61 seconds)
```

No push, PR, merge, or ticket close. No scratch windows opened.
