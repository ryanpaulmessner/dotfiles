---
id: dot-iwl
title: "Lint hook: say why a chained commit command is refused, and allow add-then-commit pairs"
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
close_reason: "Chained add and commit steps pass when nothing protected differs; a refused multi-commit line says to run one commit per command; tests through the hook."
---

First real use of lint-approval.py (2026-12-13): a docket build ran one shell line with two 'git add X && git commit' pairs. Nothing protected had changed. The hook refused with 'Cannot verify docket lint approval. Check the index and configuration.', which reads like a tool fault. Reproduced: 'git add a && git commit -m one && git add b && git commit -m two' in a docket worktree exits 2; each pair alone passes.

## Acceptance
- [ ] When nothing protected differs between HEAD, the index and the working folder, a line with several add and commit steps passes (no step can introduce a protected change).
- [ ] When it must refuse a multi-commit line, the first line says so in plain words (more than one commit in a command; run one commit per command) and keeps the fault wording for real faults.
- [ ] Tests through the hook for both.
