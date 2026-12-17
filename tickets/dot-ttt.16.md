---
id: dot-ttt.16
title: "Decrypt the Windows-encrypted files on the hard disk from Windows"
type: task
status: closed
priority: 2
parent: dot-ttt
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: ["wayfinder:task"]
created: 2026-11-22
closed: 2026-11-23
close_reason: "User chose to let the 169 Windows-encrypted files go; no decryption"
---

## Question

The checksum manifest found files on the hard disk that Windows encrypted (EFS); Linux cannot read them and the kernel logs 'encrypted i/o not supported'. They can only be decrypted from the Windows install by the account that encrypted them, which is one reason Windows stays bootable until the end. Once the manifest finishes, list every such file across all drives, then the user boots Windows and removes the encryption (the drives must be writable from Windows; they are read-only only from Linux). Re-run the manifest for those files afterwards. Until then they count as not copied.

## Notes
- 2026-11-23 claude: Answer (user, chat, 2026-11-22): let the 169 Windows-encrypted files go; they are sample and lesson material the user has not really used, not the music library. No Windows boot. They are not copied and are lost when the hard disk is reformatted. The list stays in ~/Documents/omarchy-migration/windows-encrypted-files.txt.
