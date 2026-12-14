# dot-6el.18 — Inventory leftovers

Branch `refactor/dot-6el.18-inventory-leftovers`, base `7fa905d1d7ea3aa2ff307075f6bbdf17e237d0ac`, HEAD `b64de7a`. Local commits only. No live links, packages, terminals or windows changed. Only pre-existing untracked `.pi/` remains.

## Migration for the owner

After merge, **`~/.pryrc` and `~/.stylelintrc`** will dangle on this machine. I compared home symlink targets to all deleted paths. Neither `~/.hushlogin` nor `~/.rspec` is linked here or in the Task list. Check those too on other machines. Remove only broken symlinks whose targets you confirm are the retired checkout files; keep real files and unrelated links. Markdown and Prettier links stay.

**Prettier and markdownlint-cli2 now need a separate installation** on machines that used the standalone Node recipe (e.g. project tooling or a package manager). No install/sync path supplied them through this recipe. Existing binaries were not uninstalled.

## Standards

Reviewed `git diff 7fa905d...HEAD` against AGENTS.md and the review baseline. No findings. Ticket pair committed first, then one commit per group. All hooks ran; no history edits beyond the requested ticket additions. A safety hook blocked a read-only search containing the literal merge command and a notice quoting it; reported to t16s. No merge attempted.

## Spec

- `bded0c9` — ticket and parent.
- `9f4670f` — removed `.gitmodules` (only vifm, zero gitlinks), old RuboCop action settings, logo.svg, version.txt, hushlogin, rspec and the Elixir/Erlang/Ruby taskfiles. HEAD reference check outside history found no consumers: vifm exclusions only, RSpec aliases invoke the tool not the file, no hushlogin link-list entry, no imports of the three recipes.
- `61be8aa` — removed mux alias, layout, cargo install, README mentions and stale zshenv example. Kept tmux, Cargo PATH and Rust cache.
- `364dbd3` — removed gh-dash work profile and `gh:automerge:renovate` / `gh:release`. Default profile, extension, plugin tasks and sync stay.
- `5fb9e8d` — removed Pry and Stylelint defaults and link entries, and VS Code workspace settings. No editor references found for those. Kept ctags. Per t1, kept both Markdown files and both Prettier settings with existing links: `config/nvim/lua/plugins/nvim-lint.lua:19` explicitly passes the home Markdown config; `conform.lua:19–27` invokes Prettier with config discovery.
- `9c27347` — removed Go, Node, Python, Zig and lint recipes and includes. Caller check: tracked search for taskfile paths and namespace invocations outside history found only `Taskfile.dist.yml` includes at base lines 52/55/64/67/73. Checked `taskfiles/dotfiles.yml:112–173` install/sync, root doctor and CI tasks/workflow: no calls. `ci:*` lint checks are independent.
- `b64de7a` — removed renovate.json, release manifest and private scriptless package.json. No release workflow existed. Kept CHANGELOG.md and CI. Local `.github/workflows/ci.yml` uses none of these. `gh workflow list --all` → `CI active 207979857`; Actions API → only `.github/workflows/ci.yml`, Actions enabled, 0 webhooks, no matching RELEASE/RENOVATE variable or secret names. Rulesets HTTP 403; installed apps not readable. External bot behavior cannot be ruled out.

No missing ticket items. **Docs handoff to dot-6el.13:** README.md:50,164–170,235 still describes automated releases/versioning; this build touched only the requested airmux mentions.

## Risk and verification

The remaining Task graph and shell load without the retired files. Level 4 evidence on Omarchy:

- `git diff --check 7fa905d...HEAD` clean. `docket check` valid, no errors; five pre-existing stale go warnings (dot-oqs, dot-oj7, dot-s3c, dot-v8o, dot-w6t).
- `task --list` exit 0 (63 output lines). Assertions on `task --list-all` → `task assertions passed`: install, sync, doctor, ci:run, rust:cache and gh:sync present; retired namespaces and merge shortcuts absent. All 15 remaining home file sources exist.
- `task doctor` → `Omarchy detected`, `All critical checks passed!` (checks existing links, not deployment). `git config --get user.email` resolved. `zsh -n` passed aliases and zshenv.
- Network-isolated bubblewrap, temporary HOME/ZDOTDIR, worktree zshenv/zshrc/zinitrc/aliases/config/zsh and read-only installed Zinit cache: `zsh -ic 'echo ok; alias gitconfig && ! alias mux'` → `ok`, `gitconfig='vim ~/.gitconfig'`, exit 0 with no stderr. Initial sandbox made /dev/null read-only; reran with private `/dev`.
- `task ci:run` exit 0. Tail:

```text
Ran 10 tests in 3.492s

OK
...........
----------------------------------------------------------------------
Ran 23 tests in 6.852s

OK
✅ All CI checks passed
```

Not verified: macOS shell, links and tooling (no Mac), external apps, hosted CI, fresh installs or sync (prohibited). No editor session or live terminal was changed. Review summary: Standards 0, Spec 0, Risk 2 known migration effects (two dangling links; separate editor tool provisioning). Ready for coordinator review.

## Try it

From the worktree run `task --list-all` and `task doctor`. Expect `rust:cache`, `gh:sync` and `ci:run`, no `node:` or `lint:` namespace, and all critical checks passing. After merge, open a fresh shell:

```sh
alias gitconfig
alias mux || echo 'mux retired'
command -v prettier markdownlint-cli2
for f in ~/.pryrc ~/.stylelintrc ~/.hushlogin ~/.rspec; do
  if [ -L "$f" ] && [ ! -e "$f" ]; then ls -l "$f"; fi
done
```

Expect the gitconfig alias and `mux retired`. Check any missing editor executables and inspect broken links before removing them.
