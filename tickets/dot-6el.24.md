---
id: dot-6el.24
title: "Hosted spelling check (codespell) fails on docket questions"
type: bug
status: closed
priority: 1
parent: dot-6el
blocked_by: []
related: ["dot-6el.22"]
supersedes: []
discovered_from: null
labels: []
created: 2026-12-13
closed: 2026-12-13
close_reason: "Merged in pull request 73 (owner approved, dot-q-8b24e0d7d5ab01ba). Old skip list reproduced the two findings on the records branch locally; new list gives none."
---

Owner report: pull request 72 (records) fails Lint: Spelling. The hosted workflow runs codespell with skip docs,tickets,builds, a different tool from the local typos check fixed in dot-6el.22, so it still reads questions/ and steps/ and flags a typo inside a quoted owner answer.

## Acceptance

- The hosted codespell step also skips questions and steps.
- Pull request 72's spelling check passes after it merges master.
