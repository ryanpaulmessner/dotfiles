---
id: dot-9tp
title: "Owner guard refuses a script that writes a report mentioning tickets or questions paths"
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
close_reason: "Merged in pull request 49 (owner approved, dot-q-3e05825bfe40e228). Report case passes; 14 real record writes refused in the coordinator probe; 62 hook tests and task ci:run pass."
---

2026-12-13: two research builds were refused when one Python command generated their report: 'Owner action or unclear target'. The guard treats every quoted string in a script that also writes a file as a possible destination, so report text that mentions tickets/ or questions/ paths, or the owner flag, reads as a write to a record. Refusing an unverifiable write is right; treating prose as a destination is not.

## Acceptance
- [ ] Reproduce with a Python heredoc that writes one file at a literal scratch or builds path and whose content mentions questions/x.md and tickets/y.md.
- [ ] Only arguments that are actually opened for writing count as destinations (open(..., 'w'), Path(...).write_text, shell redirections, cp and mv targets); string contents do not.
- [ ] Where the destination cannot be determined, the refusal says that and suggests writing with the file tool or splitting the command.
- [ ] Tests through the hook; a real write to questions/ from Python is still refused.
