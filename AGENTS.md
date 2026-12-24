# AGENTS.md — dotfiles

Platforms: Omarchy and macOS. Task (`taskfiles/`) configures zsh, tmux, Neovim, Ghostty and git.
Omarchy uses mise and macOS uses asdf for `.tool-versions`. `CLAUDE.md` is a symlink to this file — edit `AGENTS.md`.

## These files are live

`task dot:symlink` links each root file in its `FILES` list (`zshrc`, `zshenv`, `aliases`, `gitconfig`, `gitignore`,
`gitmessage`, ...) to `~/.<name>`. Most `config/<tool>/` directories link to `~/.config/<tool>`; see exceptions below. Editing them changes the running
environment, and the repo is public on GitHub. After a shell or git config edit, check `zsh -ic 'echo ok'` starts
cleanly and `git config --get user.email` resolves.

Machine-specific lines, secrets and key paths go in untracked `.local` files, never in the repo:

- `~/.zshrc.local` (sourced from `zshrc`), `~/.zshenv.local` (from `zshenv`), `~/.aliases.local` (end of `aliases`)
- `~/.gitconfig.local` (`[include]` in `gitconfig`; sections after the include, like `[credential]` and `[user]`, win)
- `~/.tmux.conf.local` (sourced from `config/tmux/tmux.conf`)

Tool state written through a `~/.config/<tool>` symlink lands in the repo: add it to `.gitignore`.

## Omarchy

Detected by `/usr/share/omarchy` (taskfiles and `installer/lib/detect-os.sh`); plain Arch is unsupported.

- `task dot:plan` previews file links and copies. [Owner migration](docs/config-links.md): `task dot:migrate-links`.
  Ghostty, tmux and Herdr app use real directories on both platforms; macOS also accepts old whole-folder
  Ghostty and tmux links to this checkout. `dot:symlink` skips leftover `go` state,
  `herdr` and `herdr-core` on both platforms. On Omarchy it also skips `btop`, `carapace`, `hammerspoon`,
  `lazygit` and `pg_format`, and backs up and replaces only the `nvim` directory.
  The folder loop leaves other real directories alone with a warning.
- Omarchy refresh follows file links. Keep `ghostty/config` and `tmux/tmux.conf` as regular entry files that
  load linked `house.conf` and `dotfiles.conf` respectively. `task doctor` detects overwritten copies.
- mise, not asdf: the asdf tasks are skipped and `task mise:sync` installs `.tool-versions`. `mise install`
  fails on yamllint until `uv` is installed, so the task installs `uv` first.
- Arch names the Task binary `go-task`; the installer links it as `~/.local/bin/task`.
- `config/ghostty/config` holds only includes, because Ghostty loads included files after the file that names
  them: Omarchy's stock config, then `house.conf`, then untracked `config.local`. Omarchy's live theme loads
  last and sets the colors.
- No terminal for `sudo` in an agent shell: packages need `pkexec` or the user's own terminal.
- Once local Postgres is running, run `task install:postgres-role` in your own terminal (sudo). It creates the
  login role with `CREATEDB` only if missing. `task doctor` checks it without sudo.
- Use `task nvim:restore` (included in install and sync) to install pinned plugins. `Lazy! sync` updates pins,
  and even `Lazy! restore` can rewrite `config/nvim/lazy-lock.json` on first launch.

## Herdr

`herdr-app` with herdr-core (`hc`) is primary. Keep the app open and its real directory and socket in place.
Use `scripts/config-files.sh` for atomic file replacements and Omarchy's old `copy` and `leader` mod links.
Link each tracked app file (settings, keys, local notes and personal mod files); keep state and generated files
in the real app directory. On macOS, settings and keys link to their `.mac.json` versions. Leave core unlinked until it has shared config. The unused `herdr` multiplexer
is unmanaged on both platforms. Leave Omarchy's stock config alone.
For customization follow `~/.config/herdr-app/AGENTS.md` (regenerated on startup), then `AGENTS.local.md`.

`coord [name|path]` (in `aliases`) starts or focuses a repo's coordinator by calling the skills repo's
`coordinator-start --focus`; it holds no launch logic. `task dot:symlink` links that script into `~/.local/bin`
from the installed dispatch skill, and `task doctor` checks it.

## Checks

- `task ci:run`: commit-msg checks (format, lint, Taskfile loading, installer syntax, parallel guard subset, hook
  registration, Omarchy backup and recheck service tests). Runs `ci:house-guard:test` only when `agents/claude-hooks/`
  or `agents/claude-hooks.json` is staged.
- `task ci:push`: full pre-push checks, including `task ci:hooks` and `task dot:leaks`. GitHub CI runs only by hand.
- `task ci:editorconfig:lint`: standalone, not part of pre-push. Existing files fail this check.
- `task ci:hooks`: discover all tests in `agents/claude-hooks` and print skip reasons. Requires shfmt and jq. Also runs
  skills' `pi/house-guard/test.ts` against this checkout's `agents/claude-hooks` (via `HOUSE_GUARD_HOOKS_DIR`). It reads
  `~/dev/utils/skills`, or `~/dev/skills` when that is missing (override with `SKILLS_DIR=`), and prints one skip line
  when node or the checkout is missing.
  Tests create stand-in programs with `stand_in()` from `test_stand_in.py`, never by writing a new executable: macOS
  checks each new executable on its first run, which outlasts the guards' time limits on a busy machine.
  Strip inherited `GIT_*` variables from every scratch Git subprocess. With `GIT_DIR` set by a hook, even
  `git init <tempdir>` can reinitialize the calling repository.
- `task ci:fmt:check` / `task fmt`: check / apply dprint formatting.
- Leave zsh files unformatted, including `zshrc` and `zinitrc`. Even `shfmt -ln zsh` changes the widget key
  `${widgets[complete-word]}` to `${widgets[complete - word]}` in `scripts/profile-completion.zsh`.
- `task dot:leaks`: gitleaks over full history with `.gitleaks.toml`; `.gitleaksignore` is the history baseline.
- `task doctor`: prerequisites, symlinks, that lefthook owns the git hooks, and that the dispatch recheck service
  runs once `task dot:dispatch-recheck-enable` installed it (`services/dispatch-recheck/`).
  With `hc` on PATH it runs skills' `hc-contract.py` (`scripts/herdr-contract.sh`, `SKILLS_DIR` override) and
  counts a failure on mismatch; a fresh Herdr install in `pacman.yml` runs it once without failing the install.

## Agent hooks

`task dot:symlink` links the scripts but does not register them. `task claude:hooks` (also in install and sync)
merges `agents/claude-hooks.json` into `~/.claude/settings.json`. It owns only the exact command strings in
that fragment and retires the three former `python3 -I` commands. `task doctor` checks for drift. Run these from
the main checkout. Restart Claude Code after changes.

If `~/.claude/hooks` is a real directory, keep the local policies there. To register the shared guards alongside
them, link `~/.claude/docket-hooks` to the main checkout's `agents/claude-hooks`, then run `task claude:hooks`.
This mode manages only the commands under the separate link. Check with
`agents/claude-hooks/hook-python.sh scripts/claude-hooks.py --check`. For pi, point `HOUSE_GUARD_HOOKS_DIR`
at the separate link only after reviewing how pi will retain local protections.

`task codex:hooks` (also in install and sync) merges `agents/codex-hooks.json`, the two shell guards on `^Bash$`, into `$CODEX_HOME/hooks.json` (default `~/.codex`), owning only its exact commands, and records Codex trust for those two via `codex app-server`. Codex skips untrusted hooks and runs the tool call when a hook can't run, so `task doctor` runs the guards and asks Codex they are registered, enabled and trusted. `apply_patch` edits stay unguarded: Codex sends patch text, not a path. When `~/.claude/hooks` is a real directory, it registers the guards under the separate `docket-hooks` link.

`task pi:settings` (also in install and sync) merges `agents/pi/settings.json` (`settings.mac.json` on macOS) into `~/.pi/agent/settings.json`, owning only the fragment's keys, each list (`packages`, `skills`, `defaultTools`) outright; `task doctor` reports drift and notes unloaded npm installs.

Guards need Python 3.14 or newer. `hook-python.sh` checks `python3.14` first (Homebrew on macOS), then
`python3` (Omarchy system Python). If neither works, run `task install` and `task doctor` from a human terminal.

| Script | Claude Code | pi house-guard |
| --- | --- | --- |
| `block-dangerous-shell.sh` | PreToolUse Bash | bash |
| `block-sensitive-commit.sh` | PreToolUse Bash | bash |
| `block-file-write.py` | PreToolUse Edit, Write, NotebookEdit | none |
| `recorded-asks.py` | Stop | none |
| `stalled-go.py` | Stop | none |
| `check-file.py` in skills | none | edit and write via `docket-owner.py` |

The shell guard calls `docket-owner.py`, `branch-ticket.py` for pushes and `merge-approval.py` when enabled.
The commit guard calls `lint-approval.py`. Don't register these helpers separately. Bash and file guards fail closed:
if a script goes missing or times out (15 seconds), repair the installation from a human terminal.

## Claude shell hook

`role_commands.py` uses the removal check's shell walk. For `role=owner-chat`, conflicting or unknown identity,
it refuses build launch and close-out actions, `hc run`, ticket holds, releases, step creation, closure and
status changes, Git pushes and PR creation, editing and merging. `hc send`, `keys`, `kill` and `rm` are refused
for ticket-labelled or unreadable targets. Notes, questions, reads (including `closeout.py approved`) and
messages to the repo coordinator remain available. Other commands need no Herdr lookup. All roles still pass
through the existing guards.
`hc kill` refuses unreported builds. Wait for the report, or add the `Stage log` line from the refusal to the build's
`loop.md` with a reason and retry.

Build sessions have a `ticket` label, unless `scratch=1` or `role=issue-chat` is also set. They are refused Git pushes,
pull request creation, editing and merging, dispatch launch and close-out actions, and `docket` status, hold and step
commands that name a ticket in their own checkout. The file guard refuses their edits in the repo's main checkout, except
in `builds/<ticket>/`. This covers Claude Code and pi edit tools. It does not cover shell commands that write files, Codex
`apply_patch`, or a ticket id held in a shell variable.

Only a live `role=owner-chat` session in its own main checkout can pass `--owner-request` to docket.
Quote the owner's exact request. Otherwise file normally with `docket new`. Other owner flags stay blocked.

Instruction notes: only owner chat and the repo coordinator (unscoped, in its main checkout) may write
`[instruction ` text with `docket note` or `docket update --body`, or run `instruct.py new`, `outcome` or `stop`.
Outside Herdr, a configured main checkout counts as the repo coordinator. If Herdr identity is unreadable,
retry the command. Builds report to the coordinator; ordinary notes are unaffected.

The removal check runs `shfmt --to-json` from the resolved hook directory so mise/asdf finds the repo pin.
It tries Bash, then zsh. Missing `shfmt` or failure in both dialects blocks removal candidates. Quote message
text: the guard still refuses an unquoted `rm` argument to catch wrappers it doesn't recognize.

The same walk checks Git hard resets, forced cleans, forced branch deletions and broad checkout or
restore commands. Quoted messages are treated as data. If the walk fails, the legacy text patterns
still refuse matching commands.

For `docket step create` and `ask.py step` with `--machine`, the guard requires literal machine and run values.
Each `--run` may contain at most 60 characters and no `&&`, `|` or `;`.
The guard refuses `docket question new` if its title or ask proposes filing an issue or feature request upstream with Herdr.

The same walk blocks Claude plugin and marketplace changes but allows inspection, help and quoted messages. It also refuses `pkill -f`/`--full` and `killall` (stop a process by its recorded PID with `kill <pid>`); plain `pkill <name>` stays allowed.

The shell guard refuses `gh pr merge` from sessions labelled `scope=<epic id>` before checking approval.
Scoped coordinators hand approved pull requests to the repo coordinator with a docket note.

Linked code repos (`link_guard.py`). A listed Docket ticket folder whose committed `docket.toml` sets `code_repo`
and `work_branch` links that code repo. In a linked checkout the guard refuses every direct `git push`, including
force and delete forms, and refuses `gh pr merge` into any base other than the work branch. `closeout.py publish`
from a linked ticket folder runs only from the repo coordinator (no scope label). Missing or unreadable config,
folder `docket.toml` or link, and ambiguous matches refuse in any checkout a link could cover, and the refusal
names the reason. A missing config file means no links. With readable config and no link, the rules above do not
apply. The merge approval check still follows `require-merge-approval`; the owner enables it for linked repos.

Wait for the owner to select **Approve** for the current head on docket's **Pull requests** screen. Never ask for
merge approval. A changed or unrecorded head needs fresh approval. The guard also refuses docket's `records_only`, `type_personal`,
`type_prototyping` and `approval_carried` verdicts, which upstream accepts. Get the full SHA with
`gh pr view <number> --repo <owner/name> --json headRefOid`. Run
`gh pr merge <number> --merge --repo <owner/name> --match-head-commit <sha>` alone from any directory. Never use `--auto`. The guard refuses `--squash`, `--rebase` and their short or `=true`/`=false` spellings; merge with `--merge`.
Without a repo flag or PR URL, the hook resolves the repo with `gh repo view` in the working directory.
`docket pull checkout URL --json` must return `tracked` and an absolute checkout path. Watch-only repos
cannot merge. Only `docket pull show URL --json` in that checkout can confirm approval for the exact URL and pin.
The merge and removal checks share one shfmt walk:
quoted ticket text is data, but a merge inside a shell string is refused.
The owner check treats literal ticket messages and quoted `cat > file` heredocs as data. Read-only docket
pipes still check the receiving script. When `shfmt` emits numeric operators, the guard reads the operator
at its byte offset in the command. For scratch edits, use a literal `cd` into Claude's private
`/tmp/claude-<uid>/s/<12 digits>/scratchpad` followed by `&& python3`; bind each filename once to a literal.
On macOS the guard treats `/private/tmp` as the resolved `/tmp` prefix, not links inside the Claude tree.

For other decisions, use `docket question new`. Don't pass `--owner`, write approvals directly or drive owner
controls in the running window. `agents/claude-hooks/docket-owner.py` reads record locations, owner flags
and window actions from `docket guard paths --json` once when needed. Listed commands can have non-owner
forms. Owner flags count even on unknown commands. Linked worktrees share Git's common directory.
`block-file-write.py` calls `docket-owner.py`'s `file_write` with the destination, never the edit text.
Both guards protect Git records, checkout records, docket's data under `$XDG_DATA_HOME` (default `~/.local/share`),
and `projects.toml`, `projects.local.toml` and their `docket` folder under `$XDG_CONFIG_HOME` (default `~/.config`).
Only the docket window writes approvals. If `guard paths` fails, writes use the built-in protections and docket
commands are refused. Merges still require both pull queries. For missing queries,
run `task docket:declare-guard` then `task docket:install`. Install and sync declare on both platforms before
any Docket install, and after the guards are registered so a contract error cannot leave them out. The declaration checks all `guard_paths_keys` from `docket contract --json` (or the
`DOCKET_DIR` checkout on older Docket) before writing `~/.config/docket/consumer-contract/guard-hook.json`.
Never write that file by hand: for a new version, teach `docket-owner.py` the keys and update `CONTRACT_VERSION`.
The declaring task skips when neither Docket nor the checkout is present. `task doctor` checks the declaration
when `docket` is on PATH. Docket's checked installer also requires the launcher declaration; update skills if
it reports the launcher is behind.
For owner tests use an unregistered Git repo and separate XDG config, data and runtime directories. Unknown targets
are refused. This deters mistakes; it isn't proof of identity and doesn't cover arbitrary programs or MCP tools.

## Claude Stop hook

`agents/claude-hooks/coordinator.py` checks the live Herdr role against the main checkout and the local
holders of that role. Coordinators conflict only within the same checkout and scope. No `scope` label means
repo scope. An empty or malformed scope makes identity unknown. An unreadable peer counts as a conflict
except for the repo coordinator's stalled-work query, which defers coverage to docket.
A live unlabelled session gets no reminders, even in a configured checkout. Only
when `HC_TERMINAL_ID` is unset does a configured main checkout alone qualify as a repo coordinator. Ticket,
scratch and build labels take precedence. Subagents and `stop_hook_active` continuations are excluded.
A checkout mismatch, linked worktree with a repo role, duplicate role or unreadable identity prints a diagnostic
on stderr and lets the turn end. A failed `hc get` never falls back to the folder.

`recorded-asks.py` reminds `role=owner-chat` and `role=coordinator` once when they end a turn with a question
in prose. In a listed checkout, file the ask with `docket question new` or cite an open question ID from this repo.
For an unlisted project, the reminder names the first listed checkout with a `docket.toml`. Use
`cd /listed/checkout && docket question new` and name the original project in the title. An open question ID
from any listed checkout also counts. With no usable checkout, ask in chat. A missing or unreadable config
keeps the local reminder. The hook checks successful Bash calls since the last prompt.
`DOCKET_ASK_VERBS` takes comma-separated verbs (default `question new`).

`stalled-go.py` never blocks chat. It blocks coordinators every turn with findings in their queue.
Initiative coordinators use `docket stalled --json --scope <epic>`. The repo coordinator uses `--scope repo`
with live initiative peers in the same checkout or an unreadable peer, and no flag otherwise. Docket returns
work to the repo queue when an initiative coordinator exits. `go-state.py` reads `HC_TERMINAL_ID` itself.
The checks cover:

- `docket stalled --json` tickets marked `stalled`: launch a build, record a hold with a reason, or file the pending question or owner step. Tickets in `docket capacity --json` `waiting` and tickets in `granted` with an unexpired slot are not stalled.
- `stale_holds` from `$HOME/.claude/skills/dispatch/scripts/go-state.py`: do it yourself, check the fact directly,
  or release the hold. Leave a hold that records the owner's own answer. Never file an owner step only to pass on information.
- `unreported` from the same script: read the report and review the build.

The global coordinator notifies the owner when findings change across fallback repos routed to it by
`docket coordinator --json` and leaves those actions to repo coordinators. Each global terminal remembers one
fingerprint under `$XDG_STATE_HOME/claude-hooks/stalled-go/` (default `~/.local/state/claude-hooks/stalled-go/`).
A complete empty check clears it. Failed checks log to stderr and preserve the fingerprint; other findings
can still block Stop. If state is unavailable, notices may repeat.

## Git hooks

lefthook is the only hook runner (`lefthook.yml`; installed by `task install`/`task sync` via `lefthook install`).
`core.hooksPath` must stay unset.

- pre-commit: gitleaks and dprint on staged files, then `docket check`.
- commit-msg: `cog verify` (conventional commits) and `task ci:run`.
- pre-push: `task ci:push`. Run `lefthook install` in the main checkout after pulling hook changes.

## Claude commit hook

In work repos, the hook checks new author and committer addresses against `user.email` in the dotfiles `gitconfig`.
Amend and message reuse preserve existing authors. Only the owner makes commits with `--author` for a colleague.

`agents/claude-hooks/block-sensitive-commit.sh` calls `lint-approval.py` for literal Git commits. In docket,
stage lint changes separately. The hook compares the index to HEAD. It protects:

- `scripts/gate.sh`, `scripts/lint_floor.py`, `scripts/guard-text.sh` and `scripts/guard_text.py`, not all of `scripts/`.
- Everything under `guard/`, `.cargo/` and `.github/workflows/`.
- At any depth, including under `scripts/`: `deny.toml`, `clippy.toml`, `.clippy.toml`, `rustfmt.toml`, `.rustfmt.toml`,
  `rust-toolchain`, `rust-toolchain.toml`, `mise.toml` and `.mise.toml`.
- Lint tables and profile overflow checks in every `Cargo.toml`. Dependency-only edits outside protected trees pass.

Both commit checks split commands with `commit_words.py`. It uses `shfmt` to leave out comments and heredoc text
read by programs such as `cat`, `git` or `docket`. Heredoc text stays in the check when the command also runs a
shell or a script. If `shfmt` fails, the command is refused.

For `-a`, paths or a preceding `git add`, protected files must already match the index byte for byte. Interactive commits are refused. If the hook cannot determine
which directory a commit targets, run the commit separately with a literal path instead of a shell variable.

On refusal, review the staged diff. In the printed command, replace both `TICKET` placeholders with your ticket ID
and explain what changes and why above the fingerprint. File the question in docket's main checkout.
Retry after the owner accepts that fingerprint. Like merge approval, this trusts docket records, not authenticated
identity. Agents never pass `--owner` or edit answers. An agent breaking that rule could forge an acceptance;
verifiable owner identity in docket would close this gap.

## Beads (legacy)

Never run `bd`. Use `docket` for this repo. Keep the ignores for local Beads state.

## Pointers

- Don't read `CHANGELOG.md` (release-please output, large).
- Keybindings: `KEYBINDINGS.md` and README "Unified Window/Pane Management".
- Install/bootstrap: README "Dependencies" and `installer/README.md`; plans in `docs/`; past sessions in
  `docs/sessions/`.

## Tickets

Use `docket` in checkouts with `docket.toml`. A `tickets/` directory alone does not enable tracking.
See the `tickets` skill for `ready`, `show`, `new`, `update`, `note`, `close --reason`, `dep`, `check`, `doc path`.
Run `task docket:install` to install from `~/dev/utils/docket` (override with `DOCKET_DIR`); run `docket check` after edits.
