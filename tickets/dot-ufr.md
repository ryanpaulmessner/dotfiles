---
id: dot-ufr
title: "Merge approval is looked up in the working directory's repo, not the pull request's"
type: bug
status: closed
priority: 2
parent: null
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-13
closed: 2026-12-13
close_reason: "Merged in pull request 74 (owner approved, dot-q-34aed2030010106e). Live in the main checkout: hook suite OK there, removal probes give the expected verdicts, repo config intact. A real cross-repo merge not yet exercised."
---

From the skills coordinator, 2026-12-13. It held two owner approvals for pull requests in the gw2 repo (docket questions in that repo's main checkout, both accept, URLs matching) and could not merge them from its own session, whose working directory is the skills repo:
- changing directory and merging in one command is refused as an ambiguous repository, with advice to run the merge alone;
- the merge run alone with the repo flag is refused with 'No approval on record', because the hook looks for the approval in the repo of the working directory.
The global coordinator merged them after changing directory in a separate command.

Second finding, same day: filing this ticket was refused while its body quoted the merge command literally ('Run the merge directly, not inside a shell string'). Text passed as a ticket body is not a command; same family as dot-9tp and dot-qgq.

## Acceptance
- [ ] Reproduce through the hook: approval recorded in repo B, merge of B's pull request run with the working directory in repo A.
- [ ] The approval is looked up by the pull request's own repo (from the URL or the repo flag), resolved to a configured docket checkout by its GitHub remote; the working directory does not matter.
- [ ] No approval, an approval for a different pull request, or a repo that is not a configured checkout: still refused, and the message says where it looked.
- [ ] A docket command whose body or note text merely mentions the merge command is not treated as running it; a real merge inside a shell string is still refused.
- [ ] Tests for each row.

## Notes
- 2026-12-13 user: From dot-n01 (closed as duplicate): also require that more than one configured checkout matching the remote is refused with a message that says so, and that a merge without the repo flag behaves as today.
