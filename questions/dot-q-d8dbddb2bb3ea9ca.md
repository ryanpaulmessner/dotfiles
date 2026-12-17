---
{
  "id": "dot-q-d8dbddb2bb3ea9ca",
  "ticket": "dot-6el.15",
  "title": "Discard the local Neovim lock change so the main checkout can update?",
  "kind": "confirm",
  "options": [],
  "recommendation": "yes",
  "asked_by": {
    "name": "dotfiles",
    "address": "t16s"
  },
  "status": "answered",
  "created": "2026-12-14T02:04:12.659796567Z",
  "answered": "2026-12-14T02:04:39.225948891Z",
  "answer": "accept"
}
---

Pull requests 55, 56 and 57 are merged, but the main checkout cannot move to the new master: config/nvim/lazy-lock.json has an uncommitted local change there (the live editor moved nine plugin pins forward and added gruvbox.nvim), and the merged plugin removal changes the same file. Until it updates, the shell, Ghostty, diff and Neovim changes you approved are not live and I cannot retire those three builds. Accept: I discard the local change to that one file, update the checkout, and you run task nvim:restore to put the editor back on the tracked pins (the upgrade pass, dot-6el.16, will move pins forward properly). Reject: I leave it; say what you want kept (for example gruvbox).

## Evidence
- "dot-6el.15"
- "config/nvim/lazy-lock.json"

## History
- {"at":"2026-12-14T02:04:39.225948891Z","action":"accept"}
