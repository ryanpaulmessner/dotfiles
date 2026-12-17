---
{
  "id": "dot-q-5d97decfa3a4cb09",
  "ticket": "dot-6el",
  "title": "Publish today's records with home-folder paths in them?",
  "kind": "choice",
  "options": [
    "Scrub first: I replace the home-folder prefix with ~ in the unpublished record files, then publish",
    "Publish as they are: the name is already public",
    "Scrub the 21 tracked files too, in the same pull request"
  ],
  "recommendation": "Scrub first: I replace the home-folder prefix with ~ in the unpublished record files, then publish",
  "asked_by": {
    "name": "dotfiles",
    "address": "t16s"
  },
  "status": "answered",
  "created": "2026-12-14T02:39:03.683654852Z",
  "answered": "2026-12-14T02:41:13.199467312Z",
  "answer": {
    "pick": [
      "Scrub first: I replace the home-folder prefix with ~ in the unpublished record files, then publish"
    ]
  }
}
---

The main checkout holds 191 unpublished record files (tickets, questions, steps, build briefs and reports, one handoff note). The gate now passes, so I can open the records pull request. I scanned them: no secrets, keys, host names or drive paths. But 59 of them contain absolute paths under your home folder, which include your user name; the handoff rule says no user name in tracked files of this public repo. 21 already-tracked record files contain the same kind of path, and the name equals your GitHub account name. Which do you want?

## Evidence
- "dot-6el"

## History
- {"at":"2026-12-14T02:41:13.199467312Z","action":{"pick":["Scrub first: I replace the home-folder prefix with ~ in the unpublished record files, then publish"]}}
