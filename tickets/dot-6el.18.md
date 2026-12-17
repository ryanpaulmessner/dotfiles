---
id: dot-6el.18
title: "Remove inventory leftovers the owner picked"
type: task
status: closed
priority: 2
parent: dot-6el
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-13
closed: 2026-12-13
close_reason: "Merged in pull request 51 (owner approved, dot-q-92ff035104abe3fc). Hosted CI did not start on the final head (GitHub billing); the same checks passed locally on 3a8a1c0."
---

Research: builds/dot-6el.1/report.md in the main checkout (sections by area, decision lists at the end). Owner pick dot-q-c171ef3d414b6ee1 (2026-12-13): all six. One commit per group.

## Remove
1. Nine unreferenced files: the .gitmodules entry for the missing vifm tree, .github/config/rubocop_linter_action.yml, logo.svg, version.txt, hushlogin, the rspec settings, taskfiles/elixir.yml, taskfiles/erlang.yml, taskfiles/ruby.yml. Re-check each for a reference at HEAD first (hushlogin: check the link list).
2. The mux alias, the airmux layout file, and the airmux install in the Rust tools task; mentions in README. (tmux itself stays; dot-6el.7 owns tmux.conf.)
3. The gh-dash work profile and the merge shortcuts. The extension and default profile stay.
4. Editor and language defaults: Pry, CSS, Markdown, Prettier and VS Code settings, each only after checking no editor integration or link-list entry reads it; update the link list for those removed. ctags stays.
5. Standalone task recipes for Go, Node, Python, Zig and lint that nothing calls; remove their includes. Rust cache setup stays. Anything install, sync, doctor or CI calls stays: show the caller check.
6. Renovate policy, the release manifest and package metadata, and the release workflow if one exists. First check .github/workflows and the repo's GitHub settings you can read with gh (installed apps are not readable: say so) for anything that runs them; CHANGELOG.md stays as history. If a workflow depends on release metadata that CI needs, stop and ask.

## Acceptance
- [ ] task --list parses, task doctor and task ci:run pass, zsh -ic 'echo ok' from the worktree's files in a scratch shell.
- [ ] A migration note listing live links under the home folder that will dangle after merge (hushlogin, editor defaults), for the owner to remove: the build touches nothing live.
