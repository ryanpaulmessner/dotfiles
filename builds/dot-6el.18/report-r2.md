# dot-6el.18 review follow-up

`1df3b32` updates README.md only. Removed Release Please and automatic versioning claims, identified the changelog as historical, and described the commit-msg check. This resolves the earlier docs handoff.

Verified the changelog link target exists and searched the README for remaining release claims. `git diff --check`, `task ci:run` (✅ All CI checks passed) and commit hooks passed. No tracked changes remain.
