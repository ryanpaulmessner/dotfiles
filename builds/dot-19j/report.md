# dot-19j: Work commit identities

## Summary

Local commit `eba0090b2fa31926d3bc3e4f4202214d4fb94fd7` on `fix/dot-19j-author-email` checks the committer and any new author independently against the dotfiles `user.email`. Amending or reusing a commit keeps its recorded author exempt unless the command replaces or resets the author. A single refusal explains how to retry and leaves colleague attribution to the owner. It prints neither address.

The change covers `lint-approval.py`, `WorkEmail` in `test_lint_approval.py` and the `AGENTS.md` reference. At the coordinator's request, `.gitignore` also excludes `/.pi/bifrost-*`. The shell hook and `Approval` fixture are unchanged.

## Evidence

I ran the new cases through the real hook with inert JSON, synthetic addresses and disposable homes. The initial focused runs failed on environment overrides, explicit authors, role settings and alternate config roots. Replaying the final `WorkEmail` suite against the three hook files from `2d7072f` produced 50 assertion failures and zero errors. Wrong identities returned 0 instead of 2. The updated hook passed all 16 work-email tests, which check exit codes, empty stdout and no `@` on stderr. No test payload was executed.

In a disposable repository, `git var GIT_AUTHOR_IDENT` and `git var GIT_COMMITTER_IDENT` confirmed the same order: role environment variable, command-line role settings in order, numbered role settings, checkout role setting, then `user.email`. Even a command-line `user.email` loses to a checkout role setting.

Two old dot-ebo expectations changed with coordinator confirmation:

- `test_indirect_config_needs_a_known_final_email`: a supplied include followed by matching `user.email` now fails. Later explicit matching author and committer settings pass.
- `test_matching_email_still_checks_staged_content`: a malformed numbered include plus matching `user.email` now fails at identity verification. With both role environment variables matching, the staged secret still triggers the secret refusal.

Five fresh read-only sessions found the correct identities, amend behavior and owner exception in `AGENTS.md` (5/5). Stopped with `hc kill`: `t8b`, `t8c`, `t8d`, `t8f`, `t8g`. Removal belongs to the coordinator.

## Final gates

Homebrew first on PATH, heavy commands sequential at nice 19.

- `python3 -B -m unittest discover -s agents/claude-hooks -p test_lint_approval.py`: 44 tests in 104.215s, OK.
- `task ci:hooks`: 199 tests in 373.277s, OK, no skips.
- `task -C 4 ci:run`: first run failed only dprint on two untracked Bifrost state files. After the requested ignore entry, `.pi/` disappeared from status and the rerun printed `All CI checks passed`. No state files formatted or committed.
- `git diff --check`, staged check and `git diff --check 2d7072f048925198c53799c88f15bb9717f4be4d...HEAD`: exit 0, no output. Final status clean.
- Main checkout `docket check`: valid, no errors, liveness warnings for dot-0iq and dot-4dg. Pre-commit reported unrelated ticket snapshot warnings. No leaks, formatting and conventional commit checks passed, repeat CI passed.

## Review notes

Compared against `2d7072f048925198c53799c88f15bb9717f4be4d` in this session.

**Standards:** Ready. Scratch Git uses the isolated fixture. No changes to installed hooks or settings. Minor maintenance risk: `commit_author` and `replaces_index` both recognize Git options with operands. Keep their lists aligned when extending option support.

**Spec:** Ready. The old include exception could leave a role unknown. Fixed both expectations above. Tests cover both author forms, empty and unresolved values, reset and reuse, inline/exported/inherited identities, numbered and named config, changed HOME/XDG roots, personal repos and ordinary includes. No open Important or Critical findings.

**Risk:** Ready. Matching identities must not bypass downstream checks. A separate disposable work repo with a matching explicit author and staged `clippy.toml` returned 2 with lint approval guidance. The staged-secret test also returned 2 for the intended reason. Direct hook proof, level 4. Cheapest repeat check: run the focused suite with `-k WorkEmail`.

## Remaining work and limits

No build work remains. The hook inspects literal commands, not arbitrary shell programs. It refuses opaque config sources when the final identity would require opening a supplied file. Real Git probes checked identity precedence, not actual commit creation with the commands under test. No live installation, push or PR. Publication stays with the coordinator.
