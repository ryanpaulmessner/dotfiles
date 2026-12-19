# dot-jip report: Codex sessions now run the house shell guards

Status: complete. Branch `feat/dot-jip-codex-hooks`, HEAD `2dc9cc868d9d48b5658938d206c80f1a7e817b6e`, not pushed.

## What changed

- `agents/codex-hooks.json`: Codex fragment. `PreToolUse` with matcher `^Bash$` runs
  `"$HOME/.claude/hooks/block-dangerous-shell.sh"` and `"$HOME/.claude/hooks/block-sensitive-commit.sh"`, each
  with timeout 15. It has no `onFailure`, because Codex has no such field.
- `scripts/codex-hooks.py` (`task codex:hooks`, plus `--check` for doctor):
  - Uses `$CODEX_HOME/hooks.json`, or `~/.codex/hooks.json` when `CODEX_HOME` is unset.
  - Merges the fragment the same way `claude-hooks.py` does. It owns only the fragment's exact command strings
    and keeps every other user hook and top-level key. It refuses symlinks, invalid JSON and duplicate keys,
    and writes atomically.
  - Records trust using Ryan's answer A (dot-q-4365e3373d3c4054). `codex app-server` `hooks/list` reports each
    fragment hook's `key` and `currentHash`. For each fragment hook that is enabled but not trusted, the script
    calls `config/value/write` with `hooks.state."<key>".trusted_hash` set to that hash. It computes no hashes
    itself. It never trusts other hooks and never re-enables a hook the owner disabled.
  - Both modes first run each registered command with a harmless Bash payload, which must exit 0. They then
    check that a bare `rm x` gets exit 2. Codex runs the tool call anyway when a hook exits with anything other
    than 0 or 2, so a missing script, an unsupported Python or a missing `jq` would otherwise be silent.
  - Finally, both modes ask Codex (`hooks/list`) whether each fragment hook is registered exactly once, enabled
    and `trusted`. Any other result fails, including a broken or silent app server.
  - If `codex` is not on PATH, it prints `codex not found, nothing to guard` and exits 0, so install and sync
    keep working on machines without Codex.
- `Taskfile.dist.yml`: adds the `codex:hooks` task and a "Codex hooks" doctor section that counts a failed
  `--check`.
- `taskfiles/dotfiles.yml`: adds `:codex:hooks` to `install` and `sync`, after `:claude:hooks`.
- `taskfiles/ci.yml`: adds `codex-hooks:test` to `ci:run`.
- `AGENTS.md`: one paragraph under "Agent hooks". It covers the task, trust, fail-open behaviour, what doctor
  checks, and the `apply_patch` gap.

Commits: `f122831` (fragment, script, tests), `8a74438` (tasks), `18f539f` (fix found in review),
`2dc9cc8` (docs).

## Evidence

**What I found by probing Codex 0.178 in a scratch HOME (never the live `~/.codex`):**
- Codex skips a user `hooks.json` hook until it is trusted. It gives no warning in `exec`, and `rm x` simply
  ran.
- The trust status can be read from `codex app-server` `hooks/list` (`trustStatus`, `currentHash`, `key`).
- Writing the trust entry through `config/value/write` makes the hook run without
  `--dangerously-bypass-hook-trust`.

**TDD (`scripts/test_codex_hooks.py`, 19 tests).** It runs the script with a scratch `HOME` and a fake
`codex app-server`. Red first: 15 of 18 failed because `scripts/codex-hooks.py` did not exist. It is now green.
- Seam 1: missing or empty file gets exactly the fragment, and only the fragment's two keys get trusted. Other
  user hooks and `description` are kept, and those hooks are not trusted. Stale copies are replaced.
  `CODEX_HOME` is honoured.
- Seam 2: a second run leaves the bytes unchanged and makes no trust writes. `--check` reports current, then
  fails on a removed entry, a changed entry, an untrusted, modified or disabled hook, and a missing file, and
  writes nothing in each case.
- Seam 3: a missing `~/.claude/hooks` link (exit 127) and Python 3.13 (`Guards need Python 3.14`) both make
  install and `--check` fail. A broken app server fails too.

**End to end with real Codex (`codex exec`, gpt-6-luna, scratch `HOME`).** Logs are in
`builds/dot-jip/evidence/`.
1. The fragment was in `hooks.json` but untrusted. `--check` said `... is untrusted; run task codex:hooks`
   (exit 1). Prompting `rm x` ran it: `/usr/bin/zsh -lc 'rm x' ... succeeded`, and `x` was deleted
   (`e2e-untrusted.log`).
2. Ran `scripts/codex-hooks.py` (the `task codex:hooks` body). It printed `Codex hooks: trusted the house shell
   guards`. A rerun printed `current`, and `--check` printed `current`. `config.toml` gained only the two
   `hooks.state` entries. The owner comment, inline comment, `[projects]` table and an unrelated `hooks.state`
   entry were unchanged (`config-toml.diff`).
3. In a new session:
   - `rm x` → `Command blocked by PreToolUse hook: BLOCKED: bare rm is blocked; ...`
   - `git push origin main` → `BLOCKED: agents may only push a named feature branch ...`
   - `ls` ran and printed `x`.

   `x` survived (`e2e-trusted.log`). The raw trusted log and the config diff were lost when I raced a cleanup
   against the copy. Both are transcribed verbatim from this session's captured output and marked as such.
4. `task doctor` with the scratch HOME: the Codex section printed `Codex hooks: current`. After I removed one
   entry, it printed `PreToolUse out of date; run task codex:hooks` and counted a failure. Removing the entry
   and rerunning the task restored `current`.

## Review (against a014414, run in this session)

**Standards**
- Fixed (Important): if the app server's `initialize` failed, `__init__` left the `codex app-server` process
  running. It now closes and reaps the process. Test: `test_broken_app_server_fails` (`18f539f`).
- Open (Minor):
  - `merge`, `save` and `unique_object` repeat the same shape as `scripts/claude-hooks.py`. I left them separate
    on purpose: there are only two users, and the Claude version also retires legacy commands.
  - `run_hook` represents a timeout by putting the string `'timeout'` in `returncode`. It only feeds the error
    message.

**Spec** (dot-jip and the brief)
- Done:
  - Both shell guards run on every Bash call.
  - The fragment is user-level, with `$HOME/.claude/hooks/...` strings.
  - `task codex:hooks` runs in install and sync.
  - Doctor reports drift and guards that can't run.
  - The AGENTS.md line notes the `apply_patch` gap.
  - The task records trust (answer A).
- Scope addition, approved: trust recording was not in the brief. Ryan chose it.
- The seam 3 test runs at the script's `--check`, which is exactly what doctor calls. I checked doctor itself
  by hand in step 4 rather than in a test, because doctor's other checks (SSH, mise, links) are not hermetic.

**Risk** (shared config, wire format)
- Writes to `$CODEX_HOME/config.toml` go only through Codex's own `config/value/write`. Proof: the config diff
  above.
- `hooks.json` is replaced atomically with mode 600, which matches Codex's own `config.toml` (600).
- Doctor cost: `--check` took 0.25 s in the scratch home.
- Codex's trust keys are positional (`path:event:group:hook`). If someone later adds a PreToolUse group before
  ours, our hooks become untrusted and Codex silently skips them. Doctor catches this, and rerunning the task
  fixes it. Old `hooks.state` entries are left behind and do no harm.
- The task covers only the `CODEX_HOME` it runs with. Omarchy agent accounts other than Main use their own
  `CODEX_HOME` and need `CODEX_HOME=<that home> task codex:hooks`.
- `hooks/list` and `config/value/write` are part of Codex's app-server protocol, which Codex labels
  `[experimental]`. If they change, the task fails loudly, and Codex still fails open.

## Not verified

- The interactive Codex TUI. I verified only `codex exec`; the TUI uses the same hook engine and trust state.
- macOS.
- The live `~/.codex`. As briefed, the owner or coordinator runs `task codex:hooks` after merge.

## Remaining work / discovered

- Possible ticket: guard `apply_patch`. That needs a patch-text parser in `block-file-write.py`. It is a
  documented gap, not filed.
- Possible ticket: register for non-Main Omarchy Codex accounts (see Risk).
- Unrelated: during the first gate attempt, under load average about 20, `backup/test_first_run.py` timed out
  at 15 s in `test_resume_each_write_and_restore_gate`. The rerun passed. That test may be flaky under load.

## Final gate

- Gate: `nice -n 19 task --concurrency 4 ci:run` → `✅ All CI checks passed` at `2dc9cc8`.
- Recorded with
  `(cd "~/dev/dotfiles" && python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate dot-jip --gate 'nice -n 19 task --concurrency 4 ci:run')`.
  Output: `gates feat/dot-jip-codex-hooks: ok`. The first attempt failed on the `backup/` timeout above; log at
  `builds/dot-jip/gate-fail-1.log`.
- `git status --short` shows only `?? .pi/`. It holds the harness's `jev-lens.log`, which was already there
  before this build; the gates did not create it.
- No test terminals were started, so there is nothing to `hc kill`. The scratch directory
  `/tmp/dot-jip-scratch`, which held copies of auth tokens, has been deleted.
