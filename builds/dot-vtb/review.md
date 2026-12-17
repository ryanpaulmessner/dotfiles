# Dotfiles fork review

The fork starts at `8b26d3c`. Fork PR 1 incorporated `6cba836` through `8117026`. The cached GitHub
upstream `e01b0f6` is already an ancestor. The newer tip `ee179b1` was advertised but its objects were
unavailable for review. This change covers the local delta only. Before claiming a full sync, compare
the missing commits from an authorized source, reconcile any overlap and rerun the checks.

## Decisions

| Decision | Scope | Reason |
| --- | --- | --- |
| Adopt | Docket tracking in configured checkouts and the generic coordinator launcher | Herdr owns live sessions. Skills selects the harness. |
| Adapt | Shell parsing on macOS | Bash 3.2 can parse the Python here-document outside command substitution. Read older shfmt operators from source bytes, independent of token numbers. |
| Adapt | Temporary paths and fixture tools | Normalize the system temporary directory only. Check ownership, permissions and symlinks below it. Give isolated lint tests access to Homebrew tools without inheriting a real Docket CLI. |
| Adapt | Claude registration | A separate, verified link lets shared hooks coexist with local protections. Keep all local commands and settings. |
| Adapt | Ghostty file links | A fresh Mac needs the existing Mac settings file. Other platforms can omit it. |
| Keep | Git identity and push defaults, shell overrides, Mac keybindings, terminal helpers, local configuration and historical records | These are independent of the retired launcher. |
| Drop | The dedicated legacy coordinator alias and tracker fallback in active instructions | A tickets directory alone does not select a tracker. |

## Verification

Ten quoted-message and here-document cases failed with shfmt 3.13.1 before the change.
The full guard suite now passes 183 tests, including both operator representations and system Bash syntax.
The registration suite passes 15 tests. A disposable home retained existing commands and added the five shared
hooks exactly once. Inert payloads exercised both local and shared checks. The disposable link test confirmed
the Mac include. The active installation was left alone.

The ordinary Docket check passed. The full history of tracked documents still has five pre-existing layout
errors in KEYBINDINGS.md, docs/briefs and docs/sessions. No exemptions were added.
