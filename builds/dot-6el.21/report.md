# dot-6el.21: ready for integration with dot-6el.13

**Merge dependency:** The standalone branch has one pre-existing broken session link. Per t16s, I left records untouched and verified the combined links with only `docs/sessions/` from `60ae441` overlaid in memory. Recheck after integrating .13 before closing.

Branch `docs/dot-6el.21-remove-old-plans`, base `653b7f8cdaa25b210c5eef52ced261e3053c9340`.

- `fa0db00` copied the in-progress ticket. Copied parent `tickets/dot-6el.md` was already identical (`cmp` exit 0).
- `949cd89` removed the plans and vim-test table. No inventory item became a ticket. No tracked changes remain. Left pre-existing untracked `.pi/` alone.

## Source inventory

| File | Removed or kept |
|---|---|
| `docs/ROADMAP.md` (R) | Deleted the full roadmap, including its proposal inventory and checklists. |
| `docs/ghostty-integration-plan.md` (G) | Deleted the parked plan and proposed checks. |
| `docs/NEXT-STEPS.md` (N) | Already absent at base. |
| `docs/wsl2-performance-roadmap.md` (P) | Already absent at base. |
| `docs/clipboard-integration-test.md` (C) | Already absent at base. |
| `docs/briefs/dotfiles-retro.md` (X) | Kept unchanged as a record. |
| `docs/specs/herdr-workspace.md` (H) | Kept unchanged as a record. |
| `docs/specs/herdr-workspace.design.md` (V) | Kept unchanged as a record. |
| `docs/README.md` | Replaced the dated index, writing rules and maintenance tasks with setup and history links. |
| `docs/post_install.md` | Removed Powerlevel10k instructions and Next Steps. Kept terminal restart guidance and linked the action to `task doctor`. |
| `README.md` | No roadmap or next steps at base. Kept installation, commands and key reference unchanged. |
| `installer/README.md` | Kept installer reference unchanged. No plan section. |
| `KEYBINDINGS.md` | Removed only the four vim-test entries (`tn`, `tf`, `ts`, `tl` after leader). `git grep` found `vim_test_mappings` only at its definition in `config/nvim/lua/config/keymaps.lua:229`. |

## Standards

Ready. No findings. `git diff --check 653b7f8...HEAD` clean. Both commits passed hooks. `docket check` in main: `valid: true, errors: []`, five stale go mark warnings on unrelated closed tickets. No changes to live config.

## Spec

Ready with .13. One external link dependency, no other gaps. `rg -ni 'todo|roadmap|next steps|plan(ned)?\b|vim-test|<leader>t[nfsl]' README.md KEYBINDINGS.md installer/README.md docs/*.md` returned no matches. Only `docs/README.md` and `docs/post_install.md` remain at the top of docs. `git diff --exit-code 653b7f8...HEAD -- docs/sessions docs/specs docs/briefs README.md installer/README.md` exited 0. No links target deleted sections or files.

## Risk

No runtime findings. The installer prints `docs/post_install.md` (`taskfiles/dotfiles.yml:127–131`); `test -s docs/post_install.md` passed. No install, sync, symlink, browser, preview or terminal launches. Did not judge live shortcut behavior or historical claims in records. No Critical or Important findings requiring local fixes.

Sibling overlaps: .13 `docs/post_install.md` is identical; `docs/README.md` differs only in the final link. Take .13's `sessions/archive/` after the move. .7 `KEYBINDINGS.md` edits tmux, separate from this deletion; keep `docs/ROADMAP.md` deleted despite .7 edits. Root `README.md` unchanged here. No .9 overlap.

## Relative links

Ran from the worktree, including KEYBINDINGS and rendered HTML images. The broken link is at line 271 of the 2025-11-22 reorganization note. The overlay replaces only session files, not this branch's index.

```sh
python3 - <<'PY'
from markdown_it import MarkdownIt
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit, unquote
from subprocess import check_output
from os.path import normpath
class Links(HTMLParser):
 def handle_starttag(self,tag,attrs):
  for k,v in attrs:
   if k in ('href','src') and not urlsplit(v).scheme and not v.startswith('//'): links.append((p,v))
md=MarkdownIt().enable('table')
for rev in ('local','60ae441'):
 files={Path(x):Path(x).read_text() for x in ('README.md','AGENTS.md','installer/README.md','KEYBINDINGS.md')}
 files.update({p:p.read_text() for p in Path('docs').rglob('*.md') if rev=='local' or 'sessions' not in p.parts})
 if rev!='local':
  for x in check_output(['git','ls-tree','-r','--name-only',rev,'docs/sessions'],text=True).splitlines():
   files[Path(x)]=check_output(['git','show',rev+':'+x],text=True)
 links=[]
 for p,text in files.items(): Links().feed(md.render(text))
 bad=[]
 for p,v in links:
  dest=Path(normpath(p.parent/unquote(urlsplit(v).path)))
  ok=dest in files or any(dest in f.parents for f in files) if dest.is_relative_to('docs/sessions') else dest.exists()
  if not ok or '#' in v: bad.append((str(p),v))
 print(rev,len(files),'files,',len(links),'relative links, missing or fragments:',bad)
 if rev!='local': assert not bad
PY
```

```text
local 43 files, 25 relative links, missing or fragments: [('docs/sessions/2025-11-22-tool-versions-cleanup-docs-reorganization.md', './sessions/2025-01-19-ruby-upgrade-and-cleanup.md')]
60ae441 43 files, 27 relative links, missing or fragments: []
```

## Final gates at 949cd89

```text
task dot:leaks (exit 0)
2271 commits scanned.
scanned ~6296741 bytes (6.30 MB) in 548ms
no leaks found

task ci:run (exit 0, seven suites: 7, 7, 3, 8, 16, 14, 23; all OK)
Ran 23 tests in 7.822s

OK
✅ All CI checks passed
```

## Try it

Open `docs/README.md`, follow the post-install link and check the restart and doctor instructions. In `KEYBINDINGS.md`, Motion now follows Clipboard. Documentation only; no preview or recording applies.
