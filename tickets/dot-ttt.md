---
id: dot-ttt
title: "Convert this machine from Windows to native Omarchy"
type: epic
status: closed
priority: 2
parent: null
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: ["wayfinder:map"]
created: 2026-11-22
closed: 2026-12-14
close_reason: "All child tickets closed. README updated for a reader in pull request 82 (version managers per platform, current Neovim AI plugin, how Omarchy configs are linked, pointers to the backup guide and agent hooks)."
---

## Destination

Every piece of data worth keeping lives on a native Linux filesystem with a proper mount, each copy is checksum-verified and signed off by the user, every former Windows drive is adopted natively, and Windows data that is no longer needed is removed. Omarchy is the only OS the user intends to keep.

## Notes

- Mount location: adopted drives live under `/mnt/<role>` (changed from `/data` on 2026-11-22: Steam's and Battle.net's runtime containers do not expose `/data`).
- Execution is carried on this map (override of wayfinder's plan-only default): once the route is decided, copy, format and removal steps become task tickets here.
- Standing rules (user, 2026-11-22): read-only inventory first. No delete, format, repartition or move off a drive until the user approves that specific step. Copy and verify by checksum before any removal; nothing is deleted from a source until its copy is verified and the user says so. Secrets never go in tracked files.
- This repo is public. Tickets stay generic: no drive serials, personal file names or secret names. The detailed inventory and all manifests live outside the repo in `~/Documents/omarchy-migration/` (`inventory.md`).
- Kernel device names change between boots; refer to drives by mount label or filesystem UUID.
- Skills: `omarchy` for system config, `grilling` for decisions, `research` for research tickets, `verify-before-claiming` before any sign-off request.
- Inventory headline (2026-11-22): about 6.6T used across six NTFS volumes plus a 65G WSL disk; 1.7T free on the native NVMe; about 2.5T cannot be re-downloaded, nearly all of it on one hard disk with no second copy; about 3.9T is games.

## Decisions so far

- [Decrypt the Windows-encrypted files on the hard disk from Windows](dot-ttt.16.md): not done by choice; the user let the 169 files go.
- [Build the checksum manifest of everything being kept](dot-ttt.15.md): done; hard disk read cleanly except 169 Windows-encrypted files; the comics '616' folder is an exact duplicate.
- [Step 6: reformat the 2TB SATA SSD as backup A](dot-ttt.25.md): done and verified; mounted at `/mnt/backup-a`.
- [Step 5: reformat the 1TB SATA SSD as backup B](dot-ttt.24.md): done and verified; mounted at `/mnt/backup-b`.
- [Move the API keys from files into 1Password](dot-ttt.17.md): 21 keys imported and verified; the shell loads tagged keys once per login from a memory-only cache; `devkeys` refreshes.
- [Step 4: reformat the 1TB NVMe as games drive 1](dot-ttt.23.md): done and verified; mounted at `/mnt/games1`.
- [Step 3: reformat the 240G SSD as scratch space](dot-ttt.22.md): done and verified; mounted at `/mnt/scratch`.
- [Collect every game save before any game drive is erased](dot-ttt.20.md): all found saves copied, verified and signed off; recently played games are also copied, the rest re-downloaded.
- [Export the Postgres databases from the old WSL disk](dot-ttt.18.md): 121 databases dumped and readable in the home archive; restores belong to their repos.
- [In what order are the drives emptied and reformatted?](dot-ttt.7.md): home copies first, then the small SSD, 1TB NVMe, 1TB SATA, 2TB SATA, the hard disk, and the Windows drive last; each erase step has its own ticket and approval card.
- [Compare the WSL home and services against the Omarchy home](dot-ttt.14.md): the dev tree was already complete; SSH key pair and agent history copied and verified; API keys go to 1Password and Postgres gets exported, each on its own ticket.
- [What is the target layout: which drive holds what, with which filesystem, encryption and mount point?](dot-ttt.6.md): media on the hard disk, second copy on the two SATA SSDs, games on the two NVMe drives, small SSD as scratch; btrfs per drive at `/mnt/<role>`; no drive encryption, an encrypted area for personal-identifier documents.
- [Read the health of all seven drives](dot-ttt.12.md): all pass with no bad sectors; the hard disk and the oldest SSD are old enough that neither should hold a sole copy.
- [Which data is kept, and which is let go?](dot-ttt.1.md): keep media, personal files, the old home directory and every game save; games themselves are re-downloaded, not copied (revised by the user the same day); drop browser profiles and OS leftovers.
- [Which WoW clients move to Linux, and where do logs, addons and settings live?](dot-ttt.5.md): Retail and Forever only; all combat logs kept; other versions keep addons, settings and screenshots as files.
- [Remount the Windows volumes read-only for the migration](dot-ttt.13.md): done and verified; previous fstab saved beside it.
- [Is Windows removed entirely, and when?](dot-ttt.2.md): kept bootable until every other drive is done, then removed; its drive is converted last.
- [Do the irreplaceable files get a second copy, and where?](dot-ttt.3.md): yes, on a reserved internal drive.
- [How is each copy verified and signed off?](dot-ttt.4.md): xxh manifest, re-hash of the copy, OneDrive placeholder check, per-drive approval by the user.
- [Is the ntfs3 driver safe to leave read-write on these volumes, and what read-only options should the migration use?](dot-ttt.9.md): remount with ntfs3 plain `ro`; the logged corrections were not written to disk; OneDrive placeholders and alternate streams escape a checksum compare. Report: `builds/dot-ttt.9/report.md`.
- [How does Battle.net under Wine adopt existing WoW game data without a full re-download?](dot-ttt.11.md): copy the whole Windows folder (replace, never merge) and Install or Locate each flavor; untested, forum-sourced. Report: `builds/dot-ttt.11/report.md`.
- [Can Steam on Linux reuse game files copied from the NTFS libraries, or must games be re-downloaded?](dot-ttt.8.md): probably reusable per game for Windows-only titles, unproven; pilot three games before any bulk copy. Game saves are in the Windows profile, not the libraries. Report: `builds/dot-ttt.8/report.md`.
- [What filesystem and encryption setup suits secondary data drives on Omarchy?](dot-ttt.10.md): one LUKS2 + btrfs filesystem per drive, unlocked by key file on the encrypted root, mounted by UUID at `/mnt/<role>`; no pooling. Report: `builds/dot-ttt.10/report.md`.

## Not yet specified

- Where mounts are declared (fstab, systemd units) and whether any of that belongs in dotfiles tasks.
- Steam and Battle.net library setup on the adopted drives.
- Restoring WSL service data (Postgres databases, Docker volumes) if the comparison shows anything worth keeping.
- Removing the Windows boot entry and EFI partition.
- Updating docs that still describe WSL (root AGENTS.md environment section, WoW client paths, combat-log paths in we_go_next_dev).
- An ongoing backup routine after the migration, if a backup target is chosen.

## Out of scope

- Dotfiles support for Omarchy as a platform: done under the earlier Omarchy epic.
