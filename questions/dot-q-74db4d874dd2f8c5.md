---
{
  "id": "dot-q-74db4d874dd2f8c5",
  "ticket": "dot-ttt.32",
  "title": "Routine backup: when should it run?",
  "kind": "choice",
  "options": [
    "A: nightly 03:30 with catch-up",
    "B: weekly Sunday 03:30 with catch-up",
    "C: manual, with a reminder after 7 days"
  ],
  "recommendation": "A: nightly 03:30 with catch-up",
  "asked_by": {
    "name": null,
    "address": "t1"
  },
  "status": "answered",
  "created": "2026-12-13T22:15:38.903547825Z",
  "answered": "2026-12-13T22:19:06.292223945Z",
  "answer": {
    "pick": [
      "A: nightly 03:30 with catch-up"
    ]
  }
}
---

You set Go on dot-ttt.32. Building has started; the job will not run for real until you have seen its dry run and the home exclude list (a second question will bring that list). The schedule is yours to pick. A, nightly at 03:30, and if the machine was off or in Windows at that time it runs at the next login into Omarchy. B, weekly, Sunday 03:30, same catch-up. C, no timer: a command you run when you want, with a desktop reminder if the last good run is older than 7 days. I recommend A: the media server adds files daily, the copy is incremental so a quiet night takes minutes, and catch-up covers the dual boot. Either way it is skipped quietly while a backup drive is absent only if you say so; by default a missing drive raises a notification.

## Evidence
- "tickets/dot-ttt.32.md"

## History
- {"at":"2026-12-13T22:19:06.292223945Z","action":{"pick":["A: nightly 03:30 with catch-up"]}}
