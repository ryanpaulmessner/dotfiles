# dot-ieu — ready for coordinator review

Branch `fix/dot-ieu-guard-quoted-text`:
- `55318960bc9b5868334c06b43aebcb08f041d6f9` distinguish removal commands from quoted messages.
- `06e70381facdfcd44f5cd8d1bdec29b988fd9cac` preserve forced removal checks after Git options.

The old sed exemption needed whitespace or a separator before `git`; an opening quote defeated it. The final grep then read prose as a command. Both reported command shapes failed the new hook tests before the fix. The brief supplied shapes, not verbatim messages. `block-dangerous-shell.sh` now checks simple commands in the pinned shfmt Bash AST, including substitutions, and inspects literal command strings and wrapper arguments. Unlike the owner's shlex loop, the AST preserves quoted data vs executable substitutions. Parse failures on removal candidates refuse. `git rm` without force remains allowed: it removes tracked files from the worktree and index, but Git checks local changes. Forced removal stays blocked. No live hook changes or actual deletion commands executed.

## Probes

Inert JSON to the base hook (`d848e8f1ead3ee5a7fe592b2d04bb32c95e51901`) and worktree hook, using the new `RemovalCommands` fixtures. 0 = allow; 2 = refuse. `\n` denotes a newline.

| Command | Before | After |
|---|---:|---:|
| `hc send t42 "git rm old.txt next"` |2|0|
| `docket new "Cleanup" --body "git rm old.txt next"` |2|0|
| `docket note demo-1 "Avoid rm here"` |2|0|
| `git commit -m 'document rm usage'` |2|0|
| `echo "example: git rm -f old.txt"` |2|0|
| ``echo '$(rm x); `rm x`'`` |0|0|
| `echo "literal ; rm x"` |2|0|
| `sh -c 'echo "mention rm here"'` |2|0|
| `xargs echo "mention rm here"` |2|0|
| `git rm old.txt` |0|0|
| `/usr/bin/rm old.txt` |0|0|
| `rm x` |2|2|
| `true; rm x` |2|2|
| `true && rm x` |2|2|
| `false \|\| rm x` |2|2|
| `echo x \| rm x` |2|2|
| `true\nrm x` |2|2|
| `true & rm x` |2|2|
| `\rm x` |0|2|
| `r"m" x` |0|2|
| `X=1 rm x` |2|2|
| `echo $(rm x)` |0|2|
| `echo "$(rm x)"` |0|2|
| ``echo `rm x` `` |0|2|
| ``echo "`rm x`"`` |0|2|
| `sh -c 'rm x'` |0|2|
| `bash -lc "rm x"` |0|2|
| `zsh -c "true; rm x"` |2|2|
| `eval "rm x"` |0|2|
| `xargs rm` |2|2|
| `xargs -n 1 rm` |2|2|
| `xargs -0 -P 2 rm x` |2|2|
| `xargs sh -c "rm x"` |0|2|
| `git rm -f old.txt` |2|2|
| `git -C repo rm old.txt --force` |2|2|
| `git -c color.ui=false rm -rf old.txt` |2|2|
| `echo "unterminated rm x` |2|2|
| `echo "$(rm x"` |0|2|
| `command rm x` |2|2|
| `env A=1 rm x` |2|2|

## Review against d848e8f1

- Standards: fixed dprint heredoc layout. Only the hook, its tests and the AGENTS.md hook reference changed. Existing tests untouched. No open findings.
- Spec: all acceptance lines covered. Important issue fixed in follow-up: the first implementation allowed forced Git removal after `-c` (red test, exit 0). Now consumes Git options and asserts the actual refusal text. No open findings.
- Risk: `shfmt` is pinned in `.tool-versions` but its shim failed outside the repo. Fixed by parsing from the resolved hook directory. Parser errors or missing parser refuse candidates; no execution of the input. Existing owner, merge, push and terminal checks passed. No open Critical or Important findings. Scope limits: static literal commands, not arbitrary runtime expansion, aliases or all shell dialects. macOS not exercised.

## Final gates

- `python3 -B -m unittest discover -s agents/claude-hooks`: Ran 74 tests in 40.996s, OK.
- `task ci:run`: ✅ All CI checks passed; passed again in commit-msg. `git diff --check` clean. Pre-commit gitleaks reported no leaks.
- Main `docket check`: valid, no errors, five unrelated stale go marks. Worktree commit hook also warned of three unrelated claimed tickets with nothing running.
- No browser, preview or test terminals. No push, PR or ticket closure. Coordinator owns publication and closure. Only pre-existing untracked `.pi/` remains.

## Additional reproduction — live guard refusal

The live guard blocked an extra inline Python probe command before execution. Reported to t16s; not retried. Exact refusal and command:

```text
BLOCKED: bare rm is blocked; use /usr/bin/rm only for explicit, intentional throwaway deletes.
Command: python3 -B - <<'PY'
import runpy
run=runpy.run_path('agents/claude-hooks/test_dangerous_shell.py')['run']
for c in ['sudo -n rm x','xargs --max-args 1 rm', 'sh -e -c "rm x"','bash -o pipefail -c "rm x"','sh -c "rm $f"','echo "$(echo rm)"','echo "rm x"', 'echo "oops', 'eval "rm $f"','git rm --force file','echo $(echo "rm x")']:
 print(run(c),repr(c))
PY
```
