## Summary

The Claude Code merge guard accepts docket's typed verdicts `type_personal` and `type_prototyping`, checked exactly like `records_only`, so personal and prototyping projects can merge without your Approve. Docket decides which pulls get those verdicts; the guard still requires the exact pull, `approved: true`, null `approved_at`, no extra keys and a matching head pin.

```diff
 require_approval(url, pin)
   exact keys, version 1, pull == url
-  records_only            → approved_at must be null
+  records_only | type_personal | type_prototyping → approved_at must be null
-  allow: owner_approved, records_only, approval_carried
+  allow: owner_approved, approval_carried, records_only, type_personal, type_prototyping
   head == pin
```

AGENTS.md and `agents/dev-root/AGENTS.md` name the two reasons.

Tickets: dot-hfs

## Evidence

Nothing to try by hand: a typed verdict needs docket ≥ PR 423 installed and a personal or prototyping project.

- **Before:** both valid typed answers were refused with `No approval on record`.
  **After:** `test_merge_approval` typed tests: `Ran 7 tests … OK`. Allowed: each reason with `approved: true`, null `approved_at` and the matching pin. Refused: `approved: false`, a non-null `approved_at`, an extra `approved_head` or `blockers`, `type_production`, and a moved pin. `owner_approved`, `records_only`, `approval_carried` and `blocked` tests unchanged and passing.
- Gates: `task ci:hooks` (includes skills' pi house-guard test) and `task ci:run` → both exit 0.

Follow-up outside dotfiles: skills' `closeout.py approved` still allowlists only `owner_approved` and `records_only`, so dispatch can't produce a merge command from a typed verdict yet; tracked in skills sk-zss.2. Pi and agy call this shell hook and need no change.

## Merge Danger

**Door:** two-way

**Blast Radius:** merge guard

Linked live: after merge, any repo where docket returns a typed verdict can merge without the owner's Approve. A revert restores the old refusal.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
