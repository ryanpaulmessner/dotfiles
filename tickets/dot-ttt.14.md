---
id: dot-ttt.14
title: "Compare the WSL home and services against the Omarchy home"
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
close_reason: "Dev tree already complete; SSH key pair and agent history copied and verified; API keys and Postgres are follow-up tickets"
---

## Question

Read-only. List what exists only on the WSL disk: credentials and machine-local config not yet carried over, differences between the two dev trees (uncommitted work, unpushed branches, ignored files), personal files in the home root, and service data (Postgres databases, Docker volumes; reading these needs root). The result is a carry-over list for the user to approve.

Evidence: `~/Documents/omarchy-migration/inventory.md`.

## Notes
- 2026-11-22 user: Findings (read-only comparison by checksum, 2026-11-22). Dev tree: 53 repos on the WSL disk; 51 have the same HEAD on Omarchy and the other two are ancestors of the Omarchy HEAD; every branch, tag and stash commit exists on Omarchy; the only WSL-only files are retired beads stores in two repos and files later commits deleted. Home: the SSH key pair and API key files, the GPG folder, two credential dotfiles, Docker client config and several tool logins are missing on Omarchy; three machine-local shell/git files differ and must be compared by hand, never overwritten; agent session history (four tools, about 1.7G) and a 2G project workspace exist only on WSL, plus small personal folders and loose files. Caches and toolchains are rebuildable. Not checked (needs root): the Postgres data directory and the Docker data disk. Carry-over choices are on a board card.
- 2026-11-22 user: Answer (user, board card, 2026-11-22): copy the SSH key pair and the agent session history; get all Postgres databases, especially we_go_next and the old foreman store (to be merged into the current one); Docker volumes are not needed. API key files are not copied as files: user wants them merged into 1Password and served from there. Not selected, so left on the WSL disk: GPG folder and other credential dotfiles, tool logins, the Gas City workspace, old beads stores, personal folders and loose files.
- 2026-11-22 claude: Carried over 2026-11-22 with the user's card approval, never overwriting an existing file: the SSH key pair (byte-identical to the source, private key matches the public key, modes 600/644) and the agent session history for four tools (8,745 files added; checksum re-compare shows none still missing; 74 files that differ were left as the newer Omarchy versions). A GitHub login test with the key was inconclusive: host key not in known_hosts. Follow-ups are separate tickets: API keys into 1Password, Postgres export.
