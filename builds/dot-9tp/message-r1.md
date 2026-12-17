# dot-9tp fix round 1 (from coordinator t16s)

Your coordinator is now Herdr terminal t16s, not t1. Send questions and reports to t16s.

Review of 485270d: gate reproduced (60 hook tests, `task ci:run` pass). The report case is fixed. Four
commands that master's guard refuses now pass. Each was probed through `block-dangerous-shell.sh` with the
`test_docket_owner.py` fixture (configured repo as cwd, inert input); master returns 2, your branch returns 0.

## Important: loosened real writes

1. Script piped to the interpreter:
   `cat <<'EOF' | python3` / `open('questions/q.md','w').write('x')` / `EOF`
   The heredoc rewrite only handles an interpreter on the heredoc line.
2. Writer calls outside the recognised list, with a literal record path:
   `shutil.copytree('a','questions')`, `shutil.copy2('a','questions/q.md')`,
   `Path('questions/q.md').symlink_to('x')`.
3. A recognised harmless write followed by an unrecognised one:
   `open('out','w').write('x'); import shutil; shutil.rmtree('questions')`.
4. An aliased writer: `f=open; f('questions/q.md','w')`.

The brief's rule is that anything that cannot be shown not to target a record, while naming one, is refused.
A fixed list of writer names does not meet that. Wanted behaviour: a string literal that resolves to a
protected location and is an argument or receiver of any call that is not a known read (print, read-only
open, read_text, exists, str methods and similar) is treated as a destination or as undetermined. Report
text inside `write_text(...)`, `.write(...)` and `print(...)` must still pass, as must every case in
`test_report`. Choose the mechanism; keep it small.

## Not a regression, include if cheap

Master also passes `shutil.rmtree('questions')`, `os.makedirs('steps/x')`, `os.truncate('questions/q.md', 0)`
and `Path('questions/q.md').rmdir()` on their own. The rule above should cover them; add them to the tests.
`subprocess.run([...])` and `os.system(...)` with a record path pass on both; say in the report whether the
rule now covers them or why not.

## Done when

Each case above has a test through the hook that expects refusal, the existing tests are unchanged and pass,
`python3 -B -m unittest discover -s agents/claude-hooks` and `task ci:run` pass.

Report to ~/dev/dotfiles/builds/dot-9tp/report-r2.md, then
`hc send t16s "[dot-9tp report] ~/dev/dotfiles/builds/dot-9tp/report-r2.md"`.
