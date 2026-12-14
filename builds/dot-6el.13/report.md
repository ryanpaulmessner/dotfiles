# dot-6el.13 — ready for coordinator review

**PR callout for the owner:** `66d65d4` adds only `docs/sessions/archive/*.md` to `[docs] allow` in `docket.toml`, as authorized by t16s. Docket originally rejected all 31 moves. The glob allows future matching notes too; no other path was added.

Branch `docs/dot-6el.13-docs-fixes`, base `7fa905d1d7ea3aa2ff307075f6bbdf17e237d0ac`.

- `151b1c4` supplied parent and child tickets.
- `1b86006` replaced the Powerlevel10k wizard with shell restart and doctor instructions, corrected package sync and relinking, documented Homebrew, asdf and the Ghostty target (unverified on a Mac).
- `277dcab` removed the Beads skill, selector and four Codex events. Kept the empty hook map, Codex feature switch, protective ignores and never-run-bd rule.
- `60ae441` 31 renames and reference repairs. Per t1 clarification, the retro, installer history and June migration stay in sessions; Herdr decisions and diagrams stay in specs. `docs/README.md` links all four topics and the archive. All five commits passed hooks. No tracked changes remain; pre-existing untracked `.pi/` left alone.

## Checks and review

- Standards: `git diff --check 7fa905d...HEAD` clean; staged leak and formatting checks passed. `docket check` → `valid: true, errors: []`. Five existing stale go mark warnings.
- Spec: checked `git diff 7fa905d...HEAD` and counted 31 tracked archive files. No mux section; README mux belongs to dot-6el.18. Platform removals and tmux keys are separate work. `python3 -m json.tool .codex/hooks.json` → `{"hooks": {}}`.
- Risk: no shell, terminal, installer logic or live links changed. No install or sync run. No Mac available; Ghostty package change belongs to dot-6el.8. Recheck package task list after that integration.
- `task dot:leaks`: 2248 commits scanned, no leaks found after the archive commit. `.gitleaksignore` fingerprints include paths but only for aliases, zshrc and zshrc-dorian. Its comment names the retained retro. No baseline changes.
- `task ci:run` tail:

```text
Ran 23 tests in 15.847s

OK
✅ All CI checks passed
```

## Try it

In the build worktree, open `docs/post_install.md` (no wizard), then follow `docs/README.md` to the three sessions, Herdr spec and archive. `git show --summary 60ae441` shows the 31 renames. `git show 66d65d4 -- docket.toml` shows the single glob addition.

Relative-link check (rendered Markdown including HTML images; fenced historical examples are code):

```sh
python3 - <<'PY'
from markdown_it import MarkdownIt
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit, unquote
class Links(HTMLParser):
 def handle_starttag(self,tag,attrs):
  for k,v in attrs:
   if k in ('href','src') and not urlsplit(v).scheme and not v.startswith('//'):
    links.append((p,v))
files=[Path(x) for x in ('README.md','AGENTS.md','installer/README.md')]+list(Path('docs').rglob('*.md'))
links=[]
md=MarkdownIt().enable('table')
for p in files: Links().feed(md.render(p.read_text()))
bad=[(p,v) for p,v in links if not (p.parent/unquote(urlsplit(v).path)).exists() or '#' in v]
print(len(files),'files,',len(links),'relative links, missing or fragments:',bad)
assert not bad
PY
```

Output: `47 files, 29 relative links, missing or fragments: []`.
