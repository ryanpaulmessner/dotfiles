---
id: dot-v8o
title: "Commit hook: agent commits that change docket's lint configuration need an answered owner question"
type: feature
status: closed
priority: 1
parent: null
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-13
closed: 2026-12-13
close_reason: "Claude commit hook refuses agent commits in docket that change lint configuration unless an accepted confirm question carries the change's fingerprint; 19 tests through the hook; merge-style trust, stated."
---

Requested by the skills coordinator 2026-12-13; owner decision in skills question sk-q-07b27f3d8ee41fc5 ('through docket, like merges'). Skills ticket sk-9rl (pi house-guard cases) is blocked on this.

The Claude commit hook in agents/claude-hooks refuses an agent commit in the docket repo whose staged tree changes the protected lint configuration, unless an answered docket confirm question from the owner names that change.

Rule and required test list: the docket repo, builds/docket-dnc.1/report.md, section 'Proposed global commit-hook rule' (staged index against HEAD, protected paths, semantic comparison of lint tables in every Cargo.toml, dependency-only edits pass).

## Acceptance
- [ ] The hook applies the rule to the staged tree and runs nothing from the repository to decide.
- [ ] Approval is read from an answered confirm question in docket whose evidence names the change; an environment variable, commit message or a file an agent can edit never authorises it. How the question is bound to the exact change is a design point: put it to the owner before building if it is not obvious.
- [ ] Every case in the report's required test list is a test through the real hook entry point, in fixture repos.
- [ ] Other repos and ordinary commits are unaffected; hook latency is measured.
- [ ] AGENTS.md hook notes updated.
