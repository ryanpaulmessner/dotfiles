---
{
  "id": "dot-q-c171ef3d414b6ee1",
  "ticket": "dot-6el.1",
  "title": "Inventory: which leftovers go?",
  "kind": "multi",
  "options": [
    "1. Nine unreferenced files",
    "2. mux alias and layout",
    "3. gh-dash work profile and merge shortcuts",
    "4. Unused editor and language defaults",
    "5. Standalone language task recipes",
    "6. Renovate and release machinery"
  ],
  "recommendation": "1 for certain. 3 to 6 only where you know you no longer use them; I cannot see that from the repo.",
  "asked_by": {
    "name": null,
    "address": "t1"
  },
  "status": "answered",
  "created": "2026-12-14T01:33:49.769217211Z",
  "answered": "2026-12-14T01:35:50.124358187Z",
  "answer": {
    "pick": [
      "1. Nine unreferenced files",
      "2. mux alias and layout",
      "3. gh-dash work profile and merge shortcuts",
      "4. Unused editor and language defaults",
      "5. Standalone language task recipes",
      "6. Renovate and release machinery"
    ]
  }
}
---

The full inventory is done: 591 tracked files, each classed live, dead or unclear with evidence (report attached; nothing was changed). Items already covered by your other picks (Windows and WSL, WezTerm, tmux, the herdr multiplexer config, Beads, docs) are left out here. Pick what you want removed; each becomes a reviewable ticket. Unpicked items stay.

1. Nine files nothing references: a submodule entry for a vifm folder that no longer exists, an old rubocop action config, logo.svg, version.txt, hushlogin, rspec settings, and three task files (elixir, erlang, ruby) that no Taskfile imports.
2. The mux alias and its project layout. You kept these by default in the tmux pick; pick this only if you no longer launch a project with mux.
3. The gh-dash work profile and its merge shortcuts. The extension and your default profile stay.
4. Editor and language defaults that follow you into every project: Pry, CSS, Markdown, Prettier and VS Code settings. ctags stays. Each is checked for an editor integration before it goes.
5. Standalone task recipes for Go, Node, Python, Zig and lint that you would have to call by name. Rust cache setup stays.
6. Release and bot machinery: Renovate policy, the release manifest and package metadata. Only if nothing outside the repo is configured to run them; release history stays.

Not offered, because they need a Mac or a decision you have open elsewhere: Hammerspoon, btop, lazygit, Carapace, pgFormatter, asdf, and the backup set (kept until a restore has been verified).

## Evidence
- "builds/dot-6el.1/report.md"
- "dot-6el.1"

## History
- {"at":"2026-12-14T01:35:50.124358187Z","action":{"pick":["1. Nine unreferenced files","2. mux alias and layout","3. gh-dash work profile and merge shortcuts","4. Unused editor and language defaults","5. Standalone language task recipes","6. Renovate and release machinery"]}}
