# dot-7zo.11 and dot-7zo.12 build report

Implemented and committed on `feat/dot-7zo.11-shell-cleanup` in `/home/rpmessner/dev/dot-shell-cleanup`. No push, PR, merge, ticket edits, or child agents.

Commit: `ed5ffccff33e8fb61d7c7bfa2f4d9fa0c0090808`

## Changed

- `config/zsh/editor.zsh` keeps the existing tmux command, uses `herdr-app do terminal.open --place right` outside tmux when `HC_TERMINAL_ID` is set, and otherwise runs Neovim in the current terminal. Herdr receives the caller's current directory. All three editor variables share this selection.
- `aliases` loses `fta`, `ftk`, `muxconfig`, and `coord`.
- `config/tmux/tmux.conf` loses only the `tat` binding and its comment.
- Deleted `config/sesh/sesh.toml` and `config/airmux/coordinator.yml`.
- `config/zsh/nvr.zsh`, packages, Herdr configuration, and tmux plugins are unchanged.

## Acceptance evidence

### dot-7zo.11

1. Recorded baseline before edits. In t11, `HC_TERMINAL_ID=t11` and `TMUX` was empty. Sourced the original editor file, substituted `AGENTS.md` and line 7, and evaluated the command. It returned **0**, not the ticket's expected 1. An existing attached tmux client can receive this command. The coordinator approved recording this deviation and instructed me never to repeat the baseline against the default server. I did not repeat it.
2. Herdr routing works in a real pane. `ELIXIR_EDITOR` opened `AGENTS.md` at line 7 in t18. `PLUG_EDITOR` opened `/tmp/dot-shell-editor fixture.txt` at line 7 in t1g. Neovim RPC returned `["/tmp/dot-shell-editor fixture.txt", 7]`. `ECTO_EDITOR` opened the same fixture at line 8 in t1h, with RPC returning `["/tmp/dot-shell-editor fixture.txt", 8]`. Inspected the screenshot at `/tmp/dot-shell-herdr-verified.png`; the right split shows the requested file and selected line. Chose a right pane after trying it successfully.
3. Tested the unchanged popup command on the dedicated `dot-shell-check` tmux socket with a standalone Ghostty client. The client reported `xterm-ghostty`. The actual popup Neovim process received `+7 /tmp/dot-shell-popup.txt`; its RPC returned `["/tmp/dot-shell-popup.txt", 7]`.
4. Outside both environments, t1f ran a fresh `zsh -f` with `HC_TERMINAL_ID` and `TMUX` unset. The editor opened the space-containing fixture in that terminal. Its screen showed line 7 and column 1. It exited 0 after `:qa!`.
5. Final worktree startup and CI passed, as detailed below.

The coordinator explicitly required preserving the existing nvr overrides. A full tmux shell still sets `ELIXIR_EDITOR` and `ECTO_EDITOR` to `nvr --servername ... --nostart -s ...`; `PLUG_EDITOR` keeps the popup. Captured this in the isolated tmux session. Therefore the literal requirement that all three always open a popup after full tmux startup is not met, by the coordinator's approved compatibility decision. The original nvr behavior was not changed or independently repaired.

### dot-7zo.12

1. A fresh interactive shell loading the worktree files reported all four names missing:

   ```text
   fta not found
   ftk not found
   coord not found
   muxconfig not found
   ```

2. Both obsolete configuration files are deleted in the commit. Final `test ! -e` checks passed.
3. Started a detached throwaway tmux server with the worktree configuration, then attached from standalone Ghostty. Runtime key listings contained TPM install/update bindings, tmux-yank bindings, and the existing `s`/`v` split bindings. No `tat` or prefix `C-b` binding remained. The source diff confirms no other tmux configuration changed. Closed only this test server afterward.
4. Final worktree startup and CI passed.

## Verification method and final gate

The live dotfile symlinks were not changed. `/tmp/dot-shell-zdot/.zshenv` points to the worktree's `zshenv`. Its `.zshrc` is a copy of the worktree file with only its config glob and alias source redirected to this worktree. Local configuration and normal plugins still load.

Final startup ran in a real PTY, t1m:

```sh
env ZDOTDIR=/tmp/dot-shell-zdot zsh -ic 'echo ok; for name in fta ftk coord muxconfig; do if type "$name"; then exit 1; fi; done; [[ $ELIXIR_EDITOR == $PLUG_EDITOR && $PLUG_EDITOR == $ECTO_EDITOR ]] || exit 1; git config --get user.email'
```

It exited 0 with `ok`, the four missing-name messages above, and the configured email. No startup errors appeared.

Final gate ran in t1k and exited 0:

```sh
task ci:run && git diff --check && zsh -fn config/zsh/editor.zsh && zsh -fn aliases && test ! -e config/sesh/sesh.toml && test ! -e config/airmux/coordinator.yml
```

Output:

```text
✅ All CI checks passed
```

Commit hooks also passed: gitleaks, dprint, `foreman check`, conventional-commit validation, and `task ci:run`. No hook bypass flags were used.

## Review

Reviewed the committed diff against `8a61801950d335aaad61492d61a5c1066df34169`, Standards first, then Spec, in this session without subagents.

### Standards

No Critical, Important, or Minor findings. The five-file change follows the narrow scope and preserves the working tmux branch. No new dependency, abstraction, or stateful lifecycle was introduced. Declined to judge unrelated existing shell configuration and nvr internals. Verdict: Ready.

### Spec

No open implementation findings against the coordinator-approved scope. No unrequested changes. The baseline exit-code discrepancy and nvr-versus-popup discrepancy above require the coordinator to preserve its approved interpretation when closing tickets. Declined to change nvr behavior because the coordinator explicitly prohibited it. Verdict: Ready under those decisions.

Findings: Standards 0; Spec 0 implementation findings, with two approved acceptance discrepancies recorded.

## Test issues and cleanup

- The safety hook incorrectly blocked the git deletion subcommand, then blocked a message quoting it. Reported this. The coordinator explicitly approved `/usr/bin/rm` for the two specified files followed by `git add -u`; used exactly that method.
- An initial non-PTY startup probe omitted `.zshenv`, causing missing helper errors and a gitstatus monitor error. Corrected the test setup and reran in real PTYs; both later startup checks were clean.
- An attempt to send a Vim command with `hc send` inserted text into the first test buffer instead. Closed that test pane without saving. The resulting swap interrupted the first plain-terminal probe, which exited 1. Repeated with a dedicated fixture, verified it, and removed only that test-created stale swap after checking its owning process had exited. Tracked `AGENTS.md` is unchanged.
- Closed the created editor panes and test Neovim processes. Killed only the isolated tmux server; its Ghostty process exited 0. Finished hc records remain for coordinator cleanup, per the brief.
- The worktree has no tracked changes after the commit. The pre-existing untracked `.pi/` directory remains untouched.

## Remaining work and limits

No remaining implementation work under the coordinator's approved decisions. Coordinator owns publication and ticket closure. The ticket's expected baseline exit 1 was not reproduced. Full tmux startup intentionally retains nvr behavior rather than guaranteeing popup routing for all three variables. Tested filenames include spaces; filenames containing shell/JSON metacharacters were not tested. Existing Neovim plugin notifications appeared during launch and are outside this shell-only change.
