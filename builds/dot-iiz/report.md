# dot-iiz — 7c764aa3bed3b14d5b88e236de92bac1e7fd95dc

`zshenv` now appends a missing `~/.local/bin` for non-interactive commands. The suggested append alone left it after Cargo in a Mac-like interactive child: `path_prepend` skips an entry already present. An exported `_DOTFILES_LOCAL_BIN_ADDED` records the fallback path only when added. An interactive child removes that fallback and clears the marker so unchanged `zshrc` chooses the original position. No interactive order differences in either model, including nested shells.

## Evidence

`python3 /tmp/tmp.NXKVeMp32T/test.py check` compared fcb53d15 with the worktree in fresh temporary HOMEs using `env -i HOME=<tmp> zsh -c 'print -r -- $PATH'`, `-ic`, and `-c` launching `zsh -ic`. Omarchy used the installed bootstrap and linked worktree files for the new version. Mac-like disabled only the bootstrap line in scratch copies; Linux system paths still apply. Empty zinit and config fixtures isolated the startup files. `command -v hc` used a temporary link to the installed executable; no Herdr session was launched.

Actual output, temporary HOME replaced by `~`. Each before = after line gives the full identical result for both runs.

```text
Omarchy non-interactive before = after
.git/safe/../../bin:/usr/local/sbin:~/.bin:~/.local/state/omarchy/agent-accounts/bin:~/.local/share/mise/shims:/bin:/usr/bin:/usr/ucb:/usr/local/bin:/opt/rocm/bin:~/.local/bin:~/.cargo/bin
Omarchy interactive before = after
/usr/local/opt/openssl@1.1/bin:/usr/local/opt/qt/bin:/usr/local/opt/libpq/bin:~/.dotfiles/bin:.git/safe/../../bin:/usr/local/sbin:~/.bin:~/.local/state/omarchy/agent-accounts/bin:~/.local/share/mise/shims:/bin:/usr/bin:/usr/ucb:/usr/local/bin:/opt/rocm/bin:~/.local/bin:~/.cargo/bin
Omarchy nested interactive before = after
/usr/local/opt/openssl@1.1/bin:/usr/local/opt/qt/bin:/usr/local/opt/libpq/bin:~/.dotfiles/bin:~/.local/state/omarchy/agent-accounts/bin:.git/safe/../../bin:~/.local/share/mise/shims:/usr/local/sbin:~/.bin:/bin:/usr/bin:/usr/ucb:/usr/local/bin:/opt/rocm/bin:~/.local/bin:~/.cargo/bin
Omarchy command -v hc before = after
~/.local/bin/hc

Mac-like non-interactive before
.git/safe/../../bin:/usr/local/sbin:~/.bin:/bin:/usr/bin:/usr/ucb:/usr/local/bin:~/.cargo/bin
Mac-like non-interactive after
.git/safe/../../bin:/usr/local/sbin:~/.bin:/bin:/usr/bin:/usr/ucb:/usr/local/bin:~/.cargo/bin:~/.local/bin
Mac-like interactive before = after
/usr/local/opt/openssl@1.1/bin:/usr/local/opt/qt/bin:/usr/local/opt/libpq/bin:~/.local/bin:~/.dotfiles/bin:.git/safe/../../bin:/usr/local/sbin:~/.bin:/bin:/usr/bin:/usr/ucb:/usr/local/bin:~/.cargo/bin
Mac-like nested interactive before = after
/usr/local/opt/openssl@1.1/bin:/usr/local/opt/qt/bin:/usr/local/opt/libpq/bin:~/.local/bin:~/.dotfiles/bin:.git/safe/../../bin:/usr/local/sbin:~/.bin:/bin:/usr/bin:/usr/ucb:/usr/local/bin:~/.cargo/bin
Mac-like command -v hc before: no output (not found)
Mac-like command -v hc after
~/.local/bin/hc
```

Both: `zsh -ic 'echo ok'` printed `ok` without stderr. `git config --get user.email` resolved. Main checkout `docket check`: valid, no errors. Commit hook reported unrelated ticket warnings for dot-hew, dot-td7 and dot-zng.

## Review notes

Compared `fcb53d15e2c80988a207b3016c6417fbced3d824...HEAD` in session.

- Standards: no findings. Only `zshenv` changed; existing helper, no reformat or machine paths.
- Spec: fixed the nested-order regression in the scratch proposal before commit. No open findings against dot-iiz in the models tested.
- Risk: no open findings. The fallback must not move an entry inherited without the marker. Compared all three modes with starting PATH `~/.local/bin:/usr/bin:/bin` and asserted equal order, one occurrence, plus one occurrence after repeated non-interactive startup. Both models printed `PASS including inherited and repeated startup`. A launcher that forwards PATH but strips the marker cannot distinguish the fallback from an intentional inherited entry.

## Final gates and remaining work

- `nice -n 19 task --concurrency 4 ci:run` → `✅ All CI checks passed` (exit 0).
- `nice -n 19 task --concurrency 4 ci:hooks` → `Ran 194 tests in 97.266s`, `OK` (exit 0).
- No tracked changes or new untracked paths. `git status --short -uall` before and after: `?? .pi/jev-lens.log` (pre-existing harness log left untouched).
- Coordinator: publish and verify real Mac SSH, Herdr and docket after the Mac pulls the change. No live shell files or Mac touched. No child terminals.
