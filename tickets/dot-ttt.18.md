---
id: dot-ttt.18
title: "Export the Postgres databases from the old WSL disk"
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
close_reason: "121 databases dumped and readable; restore and the foreman merge belong to their own repos"
---

## Question

User decision 2026-11-22: get all dev Postgres databases, especially the we_go_next ones and the old foreman store (to be merged into the current foreman). The data directory is version 16, readable only by root, on a read-only mount. Plan: copy the data directory to native storage with root, start a temporary Postgres 16 on the copy, dump every database, verify the dumps restore, and keep the dumps. Docker volumes are not needed.

## Notes
- 2026-11-22 user: Done 2026-11-22: user ran the export script with sudo. 121 databases dumped in custom format to ~/Archive/wsl/pg-dumps plus roles; verified by the coordinator with the local Postgres 18 tools: 121 dumps for 121 databases, every dump's table of contents reads, none unreadable. Largest: we_go_next_dev (1.4G in the database, 77M dump, 33 tables with data), foreman (128M, 24 tables), gw2_dev, beads_board_dev, hub_dev, pheonix_sandbox_dev; the rest are test and acceptance databases. A full restore has not been run. The data directory copy is kept at ~/Archive/wsl/pgdata16. Restoring we_go_next_dev and merging the old foreman store into the current one are work for those repos, not this map.
