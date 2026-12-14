## Summary

Six groups of leftovers from the inventory research, all picked by the owner, one commit per group.

```diff
-.gitmodules  logo.svg  version.txt  hushlogin  rspec  .github/config/rubocop_linter_action.yml
-taskfiles/{elixir,erlang,ruby,go,node,python,zig,lint}.yml     # standalone recipes nothing calls
-.airmux.yml   alias mux   cargo install airmux                  # mux alias and layout
-config/gh-dash/work.yml   gh:automerge:renovate   gh:release
-pryrc  stylelintrc  .vscode/settings.json
-renovate.json  .release-please-manifest.json  package.json
 README.md      # no longer claims automated releases; changelog is historical
```

Kept: tmux, the Cargo path and Rust cache, the default gh-dash profile, Markdown and Prettier settings (Neovim's lint and format config reads them), CHANGELOG.md, CI.

## Try it

In `~/dev/dotfiles-leftovers`: `task --list-all` shows `rust:cache`, `gh:sync` and `ci:run` and no `node:` or `lint:` namespace; `task doctor` passes. After merge, in a fresh shell, `alias mux` is gone and this lists the links that now dangle:

```sh
for f in ~/.pryrc ~/.stylelintrc ~/.hushlogin ~/.rspec; do
  if [ -L "$f" ] && [ ! -e "$f" ]; then ls -l "$f"; fi
done
```

## Evidence

- **Before:** `Taskfile.dist.yml` included five recipe files no install, sync, doctor or CI task called.
  **After:** `task --list` exits 0; assertions on `task --list-all` pass (install, sync, doctor, ci:run, rust:cache, gh:sync present; retired namespaces absent). All 15 remaining home-file link sources exist.
- Coordinator search for remaining references to every removed file outside history found only unrelated matches (projectionist's `package.json` rules, a spec's history line).
- A sandboxed `zsh -ic` with the worktree's shell files prints `ok`, has `gitconfig`, has no `mux`.
- `task ci:run`: `✅ All CI checks passed`, re-run by the coordinator.
- **Not verified:** macOS; whether a Renovate or release app is still installed on the GitHub repo (the API refused that read). Prettier and markdownlint-cli2 binaries were never installed by the removed Node recipe's callers, so machines that used that recipe by hand need them from elsewhere.

## Merge Danger

**Door:** two-way

**Blast Radius:** small

On this machine `~/.pryrc` and `~/.stylelintrc` become dangling links after merge; remove them by hand. No release automation remains.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
