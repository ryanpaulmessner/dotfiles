---
id: dot-rrf
title: "Run dotfiles checks locally instead of on every GitHub push and PR"
type: chore
status: closed
priority: 2
parent: null
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-17
closed: 2026-12-17
close_reason: "Merged in pull request 8, which started no GitHub checks and was approved in Docket without any. Every former CI check that really ran now runs before a push. Not tested on Omarchy or with a manual CI run. EditorConfig is a separate task that fails on 439 existing errors."
---

## For you
Pull requests in dotfiles no longer wait on GitHub CI. The same checks run on your machine before a commit or push, and CI runs only when someone starts it by hand.

## Why now
Recent CI runs took 2 to 15 minutes. On PR #2 the macOS Brewfile job ran 15 minutes and failed without a log, and a spelling failure that also fails on master blocked approval. You would rather spend local time than CI time.

## Touches
`.github/workflows/ci.yml`: drop the `push` and `pull_request` triggers and keep `workflow_dispatch`, so the file stays available for a manual run. Local coverage: make sure every job CI ran has a local equivalent in `task ci:run`, `task ci:hooks` or the lefthook hooks (spelling, Brewfile, Taskfile, Lua format and diagnostics, YAML, EditorConfig, shell lint, gitleaks history scan, guard tests, installation scripts), and say which runs at commit and which before push. Update the `AGENTS.md` Checks section and README where they say CI adds checks.

## Leaves alone
The checks themselves and their rules. Other repos. Branch protection settings on GitHub (the report says whether any require these checks).

## How to check
Open a test PR: no CI run starts. Start CI by hand from Actions: it runs. Locally, the listed tasks run each former CI job and fail on a planted spelling error. Docket's Pull requests screen shows a PR with no checks as approvable, not as failing or waiting.

## Risk or cost
Low to medium. Checks that only ran in CI (the macOS Brewfile job, the full gitleaks history scan) could stop running unless they move to a local task. Editing `.github/workflows/` needs your accepted fingerprint through the commit guard.

## Visual change
No
