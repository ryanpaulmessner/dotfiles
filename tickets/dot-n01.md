---
id: dot-n01
title: "Merge guard cannot find an approval for a pull request in another repo"
type: bug
status: closed
priority: 2
parent: null
blocked_by: []
related: ["dot-v1l"]
supersedes: []
discovered_from: null
labels: []
created: 2026-12-13
closed: 2026-12-13
close_reason: "Duplicate of dot-ufr, filed by the global coordinator from the same report; its extra acceptance points were added to dot-ufr as a note."
---

Reported by the skills coordinator (2026-12-13). A coordinator cannot merge an owner-approved pull request in a repo other than its session's working directory. Chaining a directory change with the merge is refused as an ambiguous repository, and the advice is to run the merge alone with --repo. That form, run from another repo's directory, is then refused with 'No approval on record', although the accept is recorded in the pull request's own repo (example: an accepted approval in the gw2 repo's docket records). The lookup reads approvals from the working directory's repo only.

## Acceptance

- With --repo owner/name, the approval is looked up in the configured docket repo whose Git remote matches owner/name, wherever the command is run from.
- No configured repo matches, or more than one does: refused with a message that says so.
- A merge without --repo behaves as today.
- An approval recorded in a different repo than the pull request's is never accepted.
- Tests use scratch repos and a scratch docket config.
