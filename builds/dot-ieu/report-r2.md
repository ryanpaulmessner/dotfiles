# dot-ieu round 2 — ready for review

- `b07d27eb699bb5254376f756bfd32718cdec5b77`: require shfmt alongside jq for registration and `--check`. `task doctor` calls that same check at Taskfile.dist.yml:251, not a separate prerequisite list. Test with only jq on PATH failed before and passes now, for both modes. No live registration or doctor run.
- `95d16e30230b915ccf1c1aa1bd65c07875f0b69e`: check wrappers, preserve conservative unquoted argument refusals, tighten word boundaries and retry the zsh parser. Added a differential regression test and updated the hook reference.

## Review and evidence

Standards: no open findings. Only approved paths changed. No merge advice changes. All pre-existing tests remain unchanged.

Spec: reproduced both wrong verdicts with the supplied `ieu-probe.py` and reran it after the changes. `find . -name x -exec rm {} +` switched 0 → 2 and `print -l ${(f)x} # confirm` switched 2 → 0. The other eight stayed correct. Final exit codes in file order: `0 0 0 0 2 2 2 0 0 0`. The pinned shfmt 3.14.1 supports `-ln zsh` and parsed `${(f)x}`. Commands without a candidate word skip shfmt. Real candidates retry zsh after Bash fails; failure in both dialects still blocks. No legacy fallback needed because zsh is available.

Risk: covered all requested wrappers: `find` with `-exec`, `-execdir`, `-ok`, `-okdir`, including multiple actions; shell and external `time`, `nice`, `timeout`, `watch`, GNU `parallel`, `doas`, SSH remote command strings. Preserved `xargs`, shell `-c`, `eval`, `command`, `exec`, `nohup`, `env`, `sudo`. Unknown wrappers still refuse literal unquoted `rm` arguments. No requested wrapper deliberately omitted. Deliberately not interpreting arbitrary third-party wrapper grammars, all possible option combinations, runtime-expanded executable names or remote machine configuration. `shutil.which` checks PATH presence like jq, not shim health. No macOS run.

During review, tests caught two issues in the first revision: deleting real newlines in the prefilter hid commands, and rechecking a wrapper's nested arguments rejected `env git rm` and `timeout 10 hc rm`. Both fixed and covered. No open Critical/Important findings.

## Differential corpus

Compared the actual master `444fe27e` script and the worktree script with inert hook JSON. Verified every frozen verdict in `MasterComparison` against that master revision; its hook is identical to the brief's base. 41 cases: 30 unchanged, 11 differences below. The test uses frozen expectations so CI does not depend on a moving master branch or Git history.

| Command | Master → final | Why |
|---|---|---|
| `hc send t1 "git rm docs/ROADMAP.md then go"` | 2 → 0 | quoted terminal message |
| `echo "mention rm here"` | 2 → 0 | quoted data |
| `ssh -p 2222 host "rm x"` | 0 → 2 | remote command |
| `watch -n 2 "rm x"` | 0 → 2 | repeated command |
| `parallel "rm {}" ::: a` | 0 → 2 | command template |
| `time "rm" x` | 0 → 2 | timed executable |
| `find . -exec sh -c "rm x" {} +` | 0 → 2 | nested shell command |
| `nice -n 5 "rm" x` | 0 → 2 | executable after priority |
| `timeout 2 "rm" x` | 0 → 2 | executable after duration |
| `doas -u root "rm" x` | 0 → 2 | executable after user |
| `find . -okdir "rm" {} \;` | 0 → 2 | executable in find action |

## Final gates

- `python3 -B -m unittest discover -s agents/claude-hooks`: Ran 75 tests in 32.243s, OK.
- `task ci:run`: ✅ All CI checks passed, including 10 registration tests. Passed again on both commits. No leaks. `git diff --check d848e8f1...HEAD` clean.
- Main `docket check`: valid, no errors, five unrelated stale go marks. Worktree commit hooks also noted three other claimed tickets with nothing running.
- No push, live deployment, child terminals or ticket closure. Pre-existing untracked `.pi/` only. Coordinator owns publication and closure.
