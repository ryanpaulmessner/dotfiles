---
{
  "id": "dot-q-6ce5f156a051ac2f",
  "ticket": "dot-dev",
  "title": "Should a runner read the factory blueprint now?",
  "kind": "choice",
  "options": [
    "A: keep the checklist, correct it",
    "B: read-only \"what could start\" command",
    "C: spec a launch loop"
  ],
  "recommendation": "A: keep the checklist, correct it",
  "asked_by": {
    "name": null,
    "address": "t1"
  },
  "status": "answered",
  "created": "2026-12-13T23:16:30.087044465Z",
  "answered": "2026-12-13T23:17:13.131906625Z",
  "answer": {
    "pick": [
      "A: keep the checklist, correct it"
    ]
  }
}
---

You said to revisit a runner once wake-ups and the build limit exist; they do (research in dotfiles pull request 37). Finding: the Go marks that got stranded today traced to one dead coordinator address and one stale claim, both since fixed in docket; a runner would not have prevented either. The remaining gap is that two launchers could take the same last build slot. A: keep the blueprint as a checklist I follow, correct its Go and overlap rules, and record five dispatch decisions after the one-command coordinator launch (skills sk-d3m) lands. B: build a read-only command now that explains what could start and what is held, launching still by hand. C: spec a launch loop in the skills now, with slot reservations and crash recovery; it never publishes or merges. The research recommends A.

## Evidence
- "builds/dot-dev/report-r2.md"

## History
- {"at":"2026-12-13T23:17:13.131906625Z","action":{"pick":["A: keep the checklist, correct it"]}}
