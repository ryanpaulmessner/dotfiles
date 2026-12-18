# Review: dot-22c at 4426611

Coordinator review of the build's diff against 210b747, after reading link_guard.py, the shell guard and
merge-approval.py changes in full.

## Standards

- Lookups strip inherited `GIT_*` variables. Refusal texts name the reason. Tests use made-up names only.
- No findings.

## Spec

- Every How to check item has a test: non-permitted merge base refused; feature push refused as a direct command and
  allowed only through `closeout.py publish` from the repo coordinator; work-branch, default-branch and force forms
  refused; unreadable config, folder `docket.toml`, invalid link, missing code repo and ambiguous match refuse;
  unlinked repos give the same results (existing tests unchanged); merge-approval.py exercised on a linked fixture.
- The merge approval switch is untouched, and no existing rule is relaxed.
- Decisions the build took, accepted here and stated in the PR for the owner:
  1. A missing Docket config file means no links. A link can only come from that file, so nothing is unprotected;
     an existing but unreadable file refuses.
  2. A work-branch merge in a linked repo needs the recorded approval only when `require-merge-approval` is on,
     because the ticket keeps that switch an owner step.
  3. A listed folder that is missing blocks pushes and merges on that machine until fixed (fail closed).

## Risk

- Probe of this Mac's real Docket config through the new module: no links, no refusal, 0.08 s. The approval switch
  is off here. So merging changes nothing for pushes or merges on this Mac today.
- Coordinator probe with the build's fixture: a feature push in a linked code repo is refused in all 12 forms tried
  (`env`, `nice`, `command`, absolute git path, `sh -c`, `bash -c`, `xargs`, `eval`, `&&`, `timeout`, `-c`, plain).
- Known gaps, reported by the build: Git aliases and other push tools (`gh repo sync`, GUI clients) are not
  resolved; `cd` inside loops or functions is not tracked; a wrapper hiding the `closeout.py` name is not detected.
  These are within the hook's existing "deters mistakes, not proof" limit in AGENTS.md.

Findings: Standards 0, Spec 0 (three decisions recorded), Risk 0 blocking.
