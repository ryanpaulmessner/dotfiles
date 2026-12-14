# dot-6el.21 round 2: ready for coordinator review

Merged `origin/master` at `16e10d0` into `949cd89` as `d9ca250`. No push. No tracked changes remain; pre-existing `.pi/` untouched.

## Resolution and review

- Standards: `git diff --check 16e10d0...HEAD` clean. Copied `tickets/dot-6el.md` from main and verified with `cmp`. Both match master. Main `docket check`: valid, no errors, five stale go mark warnings. Merge hook also warned about unrelated dot-6el.19.
- Spec: kept master's history index and archive link. Compared with master, the only changes are the deleted roadmap and Ghostty plan, the removed vim-test table, and the added ticket. No tmux changes lost. No open findings.
- Risk: no live config changes relative to master. The previous session link failure is resolved on the actual merged tree. No overlay required. A tracked-file search (excluding generated CHANGELOG.md per repo rule) found no Markdown or HTML links to either deletion. Historical plain-text mentions remain in records.

## Verification

Ran the Python link check reproduced below separately after resolving the conflicts, on README, AGENTS, installer/README, KEYBINDINGS and docs including the archive. Then committed and reran both gates.

```text
43 files, 27 relative links, missing or fragments: []
task ci:run (exit 0): eight suites, 86 tests, all OK
Ran 23 tests in 6.677s
OK
✅ All CI checks passed
task dot:leaks (exit 0): 2285 commits scanned, no leaks found
```

No remaining build work. To inspect, follow Archived session notes from `docs/README.md` and run `git diff 16e10d0...HEAD -- KEYBINDINGS.md`.

## Earlier guard refusal (resolved)

Stopped on the refusal below. After t16s authorized manual resolution, edited the index conflict by hand, staged it, kept the roadmap deletion with `git rm docs/ROADMAP.md`, and copied and staged the parent ticket separately. No checkout or restore.

Exact refusal and command:

```text
BLOCKED: broad git checkout/restore can discard local changes.
Command: git restore --source=origin/master --staged --worktree docs/README.md && git rm docs/ROADMAP.md && cp ../dotfiles/tickets/dot-6el.md tickets/ && git add tickets/dot-6el.md && git diff --cached --check origin/master && git diff --cached --stat origin/master && git diff --cached origin/master -- KEYBINDINGS.md tickets/dot-6el.md; python3 - <<'PY'
from markdown_it import MarkdownIt
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit, unquote
class Links(HTMLParser):
 def handle_starttag(self,tag,attrs):
  for k,v in attrs:
   if k in ('href','src') and not urlsplit(v).scheme and not v.startswith('//'): links.append((p,v))
files=[Path(x) for x in ('README.md','AGENTS.md','installer/README.md','KEYBINDINGS.md')]+list(Path('docs').rglob('*.md'))
links=[]
md=MarkdownIt().enable('table')
for p in files: Links().feed(md.render(p.read_text()))
bad=[(p,v) for p,v in links if not (p.parent/unquote(urlsplit(v).path)).exists() or '#' in v]
print(len(files),'files,',len(links),'relative links, missing or fragments:',bad)
assert not bad
PY
```
