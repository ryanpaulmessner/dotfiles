---
id: dot-b7j
title: "Guards read their protected folders and owner-only commands from docket"
type: task
status: closed
priority: 3
parent: null
blocked_by: []
related: ["dot-kqg","dot-ue4"]
supersedes: []
discovered_from: null
labels: []
created: 2026-12-15
closed: 2026-12-15
close_reason: "Merged in pull request 91 (owner approved at head 39957c2; fallback behaviour per dot-q-dc299288709bc930). Main checkout synced. Live shell guard: a write into the data folder's pulls entry is refused (newly protected); a merge of closed pull request 90 went through the new checkout lookup and was refused for lack of approval; docket commands run. Hook suite (142 tests) and task ci:run pass on a fresh checkout of master. Not verified: an allowed real merge through the new checkout lookup, macOS, pi's guard."
---

## For you
Nothing you see changes. The agent guards stop keeping their own copies of two lists that docket owns: which folders hold your records, and which docket commands only you may run. When docket adds a record folder or an owner command, the guards protect it without a dotfiles change.
## Why now
Offered by the docket coordinator on 2026-12-15, not forced: docket (tip fc0a461) now answers both with 'docket guard paths --json' and resolves a pull request's checkout with 'docket pull checkout URL --json'. Its list already names folders under your data folder (pulls, sent-back, remote, requests.json) that our copy may not cover; the build confirms which.
## Touches
agents/claude-hooks/docket-owner.py (hard-coded folder and command lists), merge-approval.py (its own loop over Git remotes to find the checkout), their tests, and the matching paragraphs of AGENTS.md.
## Leaves alone
What is allowed and refused today for the folders and commands both sides already list. The merge rule itself (docket pull show, five keys). The file guard's and pi's entry points. Docket.
## How to check
Guard tests with a stand-in docket: a folder or owner command that exists only in docket's answer is refused; if docket is missing, slow or prints something unexpected, the guards refuse rather than allow. The session replay of past commands shows no changed verdicts apart from newly protected paths.
## Risk or cost
Every guarded command gains a docket call unless the answer is cached; the two shell guards already cost two Python starts each. If docket's answer were wrong or unavailable, guards would refuse more, never less. Old docket versions without the command need a clear refusal.
## Visual change
No

## Contract
The docket coordinator names docs/guard-facts.md in docket as the contract; it was not at that path in docket's main checkout when this was filed, so ask them for its location first. Sample of 'docket guard paths --json' keys: git_common, checkout, data_root, data, config, owner_flags, owner_commands, owner_ui_send.

## Notes
- 2026-12-15 docket: Backlog: Created without an approved epic
- 2026-12-15 user: Contract location (docket coordinator, 2026-12-15): docs/guard-facts.md is on docket's integration branch feat/docket-dnc.37.3-split-desk (tip fc0a461), not on main. Read it in the docket-split worktree's docs folder, read only. The installed docket binary is built from that branch.
