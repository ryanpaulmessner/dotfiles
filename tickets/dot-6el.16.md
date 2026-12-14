---
id: dot-6el.16
title: "Neovim: upgrade pass for the pinned plugins"
type: task
status: closed
priority: 2
parent: dot-6el
blocked_by: ["dot-6el.15"]
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-13
closed: 2026-12-13
close_reason: "Merged in pull request 69 (owner approved, dot-q-cafc2c757ff63f17). Scratch-HOME evidence in the report; owner step recorded to run task nvim:restore. Blink v2 and Avante past v0.3.1 held back pending a decision on new plugins."
---

Research: builds/dot-6el.3/report.md in the main checkout (paths relative to config/nvim). Owner pick dot-q-80f34ce20e9ae231 (2026-12-13). Pick 2. After the removals ticket, so nothing about to go is upgraded.

Bring every remaining pin forward in one tested change. Three need care per the report's upgrade notes: the Markdown renderer has a removed option, Blink's main branch is version 2, Avante changed how providers are set (keep Ollama working). Same scratch-folder test rules as the removals ticket, plus: open a file of each main language and confirm the language server attaches, completion works, and the Markdown renderer draws. List each breaking change handled. If one plugin cannot be made to work, hold it at its old pin and say why.
