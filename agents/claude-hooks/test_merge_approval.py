"""Exercise the shell hook with inert command strings and an isolated approval store."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest
from unittest.mock import patch

HOOK = Path(__file__).resolve().with_name('block-dangerous-shell.sh')
URL = 'https://github.com/example/project/pull/42'
HEAD = 'a' * 40
MOVED = 'b' * 40
PIN = f'--match-head-commit {HEAD}'
MERGE = 'gh pr merge 42 --merge --repo example/project'


class MergeApproval(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.home = Path(tmp.name).resolve()
        # Commit hooks export GIT_DIR. Never pass it to scratch Git, even for init.
        self.env = {
            'HOME': str(self.home), 'PATH': f'{self.home}:{os.environ["PATH"]}',
            'XDG_CONFIG_HOME': str(self.home / 'xdg'), 'XDG_RUNTIME_DIR': str(self.home),
            # Keep the installed shfmt available to shims under the scratch HOME.
            'MISE_DATA_DIR': os.getenv('MISE_DATA_DIR', str(Path.home() / '.local/share/mise')),
            'ASDF_DATA_DIR': os.getenv('ASDF_DATA_DIR', str(Path.home() / '.asdf')),
        }
        self.switch = self.home / '.config/docket/require-merge-approval'
        self.switch.parent.mkdir(parents=True)
        self.switch.touch()
        docket = self.home / 'docket'
        docket.write_text('#!/bin/sh\n[ "$*" = "question ls --json" ] || exit 1\ncat questions.json\n')
        docket.chmod(0o755)
        gh = self.home / 'gh'
        self.env['PR_URL'] = URL
        self.env['PR_JSON'] = json.dumps(dict(headRefOid=HEAD, state='OPEN'))
        gh.write_text('''#!/bin/sh
case "$*" in
    "repo view --json url") echo '{"url":"https://github.com/example/local"}' ;;
    "pr view $PR_URL --json headRefOid,state")
        [ "$PR_MODE" != timeout ] || exec sleep 10
        printf '%s\\n' "$PR_JSON"
        [ "$PR_MODE" != fail ] ;;
    *) exit 1 ;;
esac
''')
        gh.chmod(0o755)
        self.local = self.checkout('local', 'https://github.com/example/local.git')
        self.project = self.checkout('project', 'git@github.com:example/project.git')
        self.questions = self.project / 'questions.json'
        self.config = self.home / 'xdg/docket/config.toml'
        self.config.parent.mkdir(parents=True)
        self.configure(self.local, self.project)

    def checkout(self, name, remote):
        path = self.home / name
        path.mkdir()
        subprocess.run(['git', '-C', path, 'init', '-q'], env=self.env, check=True)
        subprocess.run(['git', '-C', path, 'remote', 'add', 'origin', remote], env=self.env, check=True)
        (path / 'questions.json').write_text('[]')
        return path

    def configure(self, *paths):
        self.config.write_text('repos = ' + json.dumps(list(map(str, paths))))

    def approve(self, path, url=URL):
        (path / 'questions.json').write_text(json.dumps([dict(kind='confirm', status='answered',
                                                              answer='accept', evidence=[url],
                                                              history=[dict(action='accept', head=HEAD)])]))

    def check(self, command, code, reason=''):
        result = subprocess.run([HOOK], cwd=self.local, text=True, capture_output=True,
                                env=self.env,
                                input=json.dumps({'cwd': str(self.local), 'tool_input': {'command': command}}))
        self.assertEqual(result.returncode, code, result.stderr)
        self.assertNotIn('docket question', result.stderr)
        self.assertIn(reason, result.stderr)
        if code == 2:
            self.assertIn('gh pr view <number> --repo <owner/name> --json headRefOid', result.stderr)
            self.assertIn('--match-head-commit <sha>', result.stderr)
            self.assertIn("Only the owner can approve this PR by selecting Approve on docket's Pull requests screen. "
                          "Do not ask for approval.", result.stderr)

    def test_moved_head(self):
        self.approve(self.project)
        self.env['PR_JSON'] = json.dumps(dict(headRefOid=MOVED, state='OPEN'))
        for pin in (HEAD, MOVED):
            self.check(f'{MERGE} --match-head-commit {pin}', 2, 'approve again')

    def test_history(self):
        accepted = dict(action='accept', head=HEAD)
        for history in (None, [], [dict(action='accept')], [accepted, dict(action='reject', head=HEAD)],
                        [accepted, None], [accepted, dict(action='accept', head=MOVED)]):
            with self.subTest(history=history):
                question = dict(kind='confirm', status='answered', answer='accept', evidence=[URL])
                if history is not None:
                    question['history'] = history
                self.questions.write_text(json.dumps([question]))
                self.check(f'{MERGE} {PIN}', 2, 'approve again')

    def test_invalid_pr(self):
        self.approve(self.project)
        for value in ('junk', '[]', '{}', json.dumps(dict(state='OPEN', headRefOid='x' * 40)),
                      json.dumps(dict(headRefOid=HEAD)), json.dumps(dict(state='CLOSED', headRefOid=HEAD)),
                      json.dumps(dict(state='MERGED', headRefOid=HEAD))):
            with self.subTest(value=value):
                self.env['PR_JSON'] = value
                self.check(f'{MERGE} {PIN}', 2, URL)

    def test_failed_read(self):
        self.approve(self.project)
        for mode in ('fail', 'timeout'):
            with self.subTest(mode=mode):
                self.env['PR_MODE'] = mode
                self.check(f'{MERGE} {PIN}', 2, f'Could not read {URL}')

    def test_pin(self):
        self.approve(self.project)
        for args, reason in (('', 'Require'), ('--match-head-commit abc', 'Require'),
                             (f'{PIN} --match-head-commit={HEAD}', 'Duplicate'),
                             (f'--match-head-commit {MOVED}', 'Wrong head pin'),
                             ('--match-head-commit "$HEAD"', 'literal'),
                             (f'{PIN} --auto', '--auto'), (f'--auto=true {PIN}', '--auto')):
            with self.subTest(args=args):
                self.check(f'{MERGE} {args}', 2, reason)

    def test_cross_repo(self):
        self.approve(self.project)
        for args in ('42 --merge --repo example/project', URL, '-Rexample/project 42'):
            with self.subTest(args=args):
                self.check(f'gh pr merge {args} {PIN}', 0)

    def test_remote_spellings(self):
        self.approve(self.project)
        for remote in ('https://github.com/example/project.git', 'git@github.com:example/project',
                       'ssh://git@github.com/example/project.git', 'https://github.com/Example/Project'):
            with self.subTest(remote=remote):
                subprocess.run(['git', '-C', self.project, 'remote', 'set-url', 'origin', remote],
                               env=self.env, check=True)
                self.check(f'gh pr merge {URL} {PIN}', 0)

    def test_missing_checkout(self):
        self.approve(self.project)
        self.configure(self.local)
        self.check(f'gh pr merge {URL} {PIN}', 2, f'No configured checkout for example/project in {self.config}')

    def test_duplicate_checkout(self):
        self.approve(self.project)
        other = self.checkout('other', 'https://github.com/example/project')
        self.configure(self.local, self.project, other)
        self.check(f'gh pr merge {URL} {PIN}', 2, f'Multiple configured checkouts for example/project in {self.config}')

    def test_wrong_record(self):
        message = f'No approval on record for {URL}. Checked {self.project}'
        self.check(f'gh pr merge {URL} {PIN}', 2, message)
        self.approve(self.project, URL + '1')
        self.check(f'gh pr merge {URL} {PIN}', 2, message)
        self.approve(self.local)
        self.check(f'{MERGE} {PIN}', 2, message)

    def test_shared_walk(self):
        self.approve(self.project)
        parser = self.home / 'shfmt'
        self.env['REAL_SHFMT'] = shutil.which('shfmt')
        parser.write_text('#!/bin/sh\necho call >> "$HOME/calls"\nexec "$REAL_SHFMT" "$@"\n')
        parser.chmod(0o755)
        self.check('gh pr list --repo example/project', 0)
        self.check(f'command gh pr merge {URL} {PIN}; echo "rm"', 0)
        self.assertEqual((self.home / 'calls').read_text(), 'call\n')

    def test_multiple_and_nested_commands(self):
        self.approve(self.project)
        self.check(f'gh pr merge {URL} {PIN}; gh pr merge 43 --repo example/project', 2, 'Require')
        self.env['PR_URL'] = URL + '1'
        self.check(f'docket note dot-123 "$(gh pr merge {URL}1 {PIN})"', 2, 'No approval')

    def test_implicit_repo(self):
        self.env['PR_URL'] = URL.replace('project', 'local')
        self.approve(self.local, self.env['PR_URL'])
        self.configure(self.project)
        self.check(f'gh pr merge 42 {PIN}', 0)

    def test_quoted_data(self):
        for cmd in ('docket new title --body', 'docket note dot-123', 'echo'):
            with self.subTest(cmd=cmd):
                self.check(f"{cmd} 'Use gh pr merge 42 --repo example/project here'", 0)
                self.check(f"{cmd} 'Use `gh pr merge 42` here'", 0)

    def test_shell_strings(self):
        self.approve(self.project)
        for cmd in ('sh -c', 'eval', 'env bash -lc', 'watch', 'ssh host', 'parallel'):
            with self.subTest(cmd=cmd):
                self.check(f"{cmd} 'gh pr merge {URL} {PIN}'", 2, 'not inside a shell string')

    def test_unclear_target_or_chain(self):
        for command in ('gh pr merge --merge', 'cd .; gh pr merge 42'):
            with self.subTest(command=command):
                self.check(command, 2, 'In the PR repository, run this command alone: '
                           'gh pr merge <number> --merge --repo <owner/name>')

    def test_unreadable_approval_store(self):
        self.questions.write_text('invalid')
        self.check(f'gh pr merge {URL} {PIN}', 2, 'Could not read merge approvals')

    def test_joined_words_require_approval(self):
        for spelling in ("gh p'r' merge", "gh pr 'mer'ge", 'gh pr mer\\\nge',
                         'g"h" p\\r m"er"ge', 'g\\\nh pr merge'):
            with self.subTest(spelling=spelling):
                self.check(f'{spelling} {URL} {PIN}', 2, f'No approval on record for {URL}.')

    def test_approved(self):
        self.approve(self.project)
        self.check(f'{MERGE} {PIN}', 0)
        self.check(f"g'h' p'r' mer'ge' {URL} --match-head-commit={HEAD}", 0)

    def test_bad_quotes(self):
        self.check("g'h' p'r' mer'ge' '42", 2, 'gh pr merge')

    def test_unclear_merge(self):
        for command in ('gh pr "$action" 42', 'gh "$group" merge 42',
                        'bash -c "gh p\'r\' merge 42"', 'echo `gh pr merge 42`'):
            with self.subTest(command=command):
                self.check(command, 2, 'gh pr merge')

    def test_everyday_commands_without_approval(self):
        for command in ('gh pr list --repo "$R" --json number',
                        'gh -R "$R" pr view 5', 'gh --repo "$R" pr view 5',
                        'gh --repo="$R" pr checks 5', 'gh --hostname "$HOST" pr list',
                        'B=x; gh pr create --base main --head $B --title t --body-file f.md',
                        'for r in a b; do gh pr list -R o/$r; done',
                        'gh api repos/o/n/pulls/$N', 'gh pr checks "$PR"',
                        'gh run list --limit 3'):
            with self.subTest(command=command):
                self.check(command, 0)

    def test_repo_value_is_not_a_subcommand(self):
        self.check('gh -R "$R" pr merge 42', 2, 'Ambiguous repository')
        self.check('gh -R "$R" pr "$action" 42', 2, 'Use literal subcommands')

    def test_unrelated_command(self):
        self.check(f'gh pr view {URL} --json headRefOid,state', 0)
        self.check('cd .; gh pr view 42 --json mergeStateStatus', 0)

    def test_disabled(self):
        self.switch.unlink()
        self.check(f'gh pr merge {URL}', 0)


class CommitHookIsolation(unittest.TestCase):
    def test_scratch_setup_leaves_calling_repository_untouched(self):
        with tempfile.TemporaryDirectory() as directory:
            bare = Path(directory).resolve()
            env = {'PATH': os.environ['PATH'], 'HOME': str(bare)}
            subprocess.run(['git', '-C', bare, 'init', '--bare', '-q'], env=env, check=True)
            before = (bare / 'config').read_bytes()
            caller = {k: v for k, v in os.environ.items() if not k.startswith('GIT_')}
            with patch.dict(os.environ, dict(caller, GIT_DIR=str(bare)), clear=True):
                fixture = MergeApproval()
                self.addCleanup(fixture.doCleanups)
                fixture.setUp()
            self.assertEqual((bare / 'config').read_bytes(), before)
            self.assertTrue((fixture.project / '.git/config').is_file())


if __name__ == '__main__':
    unittest.main()
