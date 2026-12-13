---
{
  "id": "dot-q-b6e3ab664ee7ea12",
  "ticket": "dot-dev",
  "title": "Factory blueprint: what happens next?",
  "kind": "choice",
  "options": [
    "Fix the six disagreements; keep it a description I follow by hand; revisit a runner after wake-ups and the build limit exist",
    "Fix the draft, then build the read-only next-step script (option B in the report)",
    "Go for a runner now (option C): spec it with /tight-spec",
    "Park the blueprint; docket feed work only"
  ],
  "recommendation": "Fix the six disagreements; keep it a description I follow by hand; revisit a runner after wake-ups and the build limit exist",
  "asked_by": {
    "name": null,
    "address": "t1"
  },
  "status": "answered",
  "created": "2026-12-13T19:16:16.231910566Z",
  "answered": "2026-12-13T19:17:07.359492692Z",
  "answer": {
    "pick": [
      "Fix the six disagreements; keep it a description I follow by hand; revisit a runner after wake-ups and the build limit exist"
    ]
  }
}
---

No runner exists: there is a draft blueprint (builds/dot-dev/blueprint-draft.yaml) and one hand-run pilot that found six places where it disagrees with the real flow (the main one: recording each stage edits the ticket file, so every stage change needs its own commit and pull request). Meanwhile docket is growing the feed itself: go marks, the go queue, soon wake-ups and a build limit.

## Evidence
- "builds/dot-dev/report.md"
- "dot-dev"

## History
- {"at":"2026-12-13T19:17:07.359492692Z","action":{"pick":["Fix the six disagreements; keep it a description I follow by hand; revisit a runner after wake-ups and the build limit exist"]}}
