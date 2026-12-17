# Review of dot-4dg against master 857cf4a

Merges upstream from 6cba836 through 84ac2d8. No upstream commit is missing.

## Decisions

| Upstream change | Decision | Note |
| --- | --- | --- |
| dot-98a: coordinator scopes, and no merges from scoped sessions | Adopt | Kept the fork's `go` and `restart` role checks (dot-aez) beside it. |
| dot-zng: stalled reminders limited to the coordinator's own queue | Adopt | Reminds on every turn with findings, not once. |
| dot-td7: accept `approved_at` in merge approvals | Adopt | The installed Docket already returns this field. |
| dot-iiz: `~/.local/bin` on PATH for SSH commands | Adopt | Checked under macOS zsh. |
| dot-krt: Mac fixes for numeric operators and temporary paths | Adopt | Replaces the fork's equivalent fix in `docket-owner.py` from dot-vtb. |
| Build records and tickets for those five | Adopt | Records only. |

## Conflicts

- `role_commands.py`: kept both sides.
- `docket-owner.py`: took upstream's file whole. The fork's change there did the same job.
- `test_lint_approval.py`: took upstream's fixture. Kept the `shutil` import that the work email tests need.

The fork still differs from upstream in the guards by the system Bash parsing fix, the `go` and `restart` role checks,
and tests for operator encodings and system Bash. All 66 owner and lint guard tests pass with upstream's
`docket-owner.py`, including those fork tests.

## Standards and Spec

No findings. Git identity, aliases, zshrc, app config, tasks, scripts and CI are identical to the fork's master.

## Risk

The guards and the Stop hook change for every future session. `zshenv` runs in every zsh. In a disposable home a
non-interactive shell gained one `~/.local/bin` entry, an interactive child removed it for zshrc to place, and an
existing entry kept its position.
