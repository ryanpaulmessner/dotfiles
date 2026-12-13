---
id: dot-ttt.17
title: "Move the API keys from files into 1Password"
type: task
status: closed
priority: 2
parent: dot-ttt
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: ["wayfinder:task"]
created: 2026-11-22
closed: 2026-11-22
close_reason: "21 keys in 1Password; shell loads tagged keys once per login; devkeys refreshes"
---

## Question

User decision 2026-11-22: API key and token files from the old WSL home are not carried over as files; they are merged into 1Password and made available from there. Decide how shells and tools read them (1Password CLI, shell plugin or env injection in the untracked local shell files), have the user add the entries, and update anything that reads the old file locations. No key value or key file path goes into a tracked file.

## Notes
- 2026-11-22 claude: 2026-11-22: user ran the import script; 21 API Credential items created in the 1Password vault Dev Keys. Verified by the coordinator: each item's value hashes equal to its source file (21 of 21), no value printed. Still open: how shells and tools read the keys (three variables are exported from files that do not exist on Omarchy).
- 2026-11-22 user: Done 2026-11-22. User chose 'load once per login, keep in memory' and asked in chat for a refresh command. Implemented in the untracked ~/.zshrc.local (backup beside it): every item in the Dev Keys vault tagged shell-env is exported as a variable named after the item, cached in a 0600 file under the runtime directory (memory-only, gone at logout); a terminal shell loads it on first use; 'devkeys' re-reads everything from 1Password and 'devkeys -l' loads the cache into an already open shell. Adding a key = create a tagged item, run devkeys. Verified: the three tagged keys load with values hashing equal to the old files; a fresh shell starts in 0.17s and gets them from the cache; non-terminal shells never call 1Password. Follow-ups outside this map: three repos still reference key files under ~/.ssh by path, and the root AGENTS.md still says secrets live in ~/.ssh. Note: ANTHROPIC_API_KEY is exported in new shells again, as it was on WSL.
