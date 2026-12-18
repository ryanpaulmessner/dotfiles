"""Exercise Claude PreToolUse payloads against disposable Git checkouts."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from test_docket_owner import stub_paths

HOOK = Path(__file__).resolve().with_name('block-file-write.py')


class FileWrite(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        tmp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(tmp.cleanup)
        cls.home = Path(tmp.name)
        cls.repo = cls.home / 'configured'
        cls.link = cls.home / 'linked'
        cls.scratch = cls.home / 'scratch'
        cls.env = dict(HOME=tmp.name, PATH=os.environ['PATH'], XDG_RUNTIME_DIR=tmp.name)
        stub_paths(cls.home, cls.env)
        cls.config = cls.home / '.config/docket/config.toml'
        cls.config.parent.mkdir(parents=True)
        cls.config.write_text('repos = ["~/configured"]\n')
        for cmd in (['init', '-q', cls.repo], ['init', '-q', cls.scratch],
                    ['-C', cls.repo, '-c', 'user.name=test', '-c', 'user.email=test@example.org',
                     'commit', '-q', '--allow-empty', '-m', 'init'],
                    ['-C', cls.repo, 'worktree', 'add', '-q', '--detach', cls.link]):
            subprocess.run(['git', *cmd], env=cls.env, check=True)

    def check(self, name, code, *, cwd=None, env=None, refusal='ask the owner through a docket question', **fields):
        payload = {'hook_event_name': 'PreToolUse', 'cwd': str(cwd or self.repo),
                   'tool_name': name, 'tool_input': fields}
        result = subprocess.run([sys.executable, '-I', HOOK], cwd=self.scratch, env=env or self.env, text=True,
                                capture_output=True, input=json.dumps(payload))
        self.assertEqual(result.returncode, code, result.stderr)
        if code:
            self.assertIn(refusal, result.stderr)
        elif env and env.get('FAILURE'):
            self.assertEqual(result.stderr, 'Docket: guard paths unavailable; using built-in protections.\n')
        else:
            self.assertEqual(result.stderr, '')

    def test_fallback_allows_ordinary_and_inventory_only_writes(self):
        env = dict(self.env, FAILURE='old')
        for path in ('README.md', '~/.local/share/docket/future/a'):
            self.check('Write', 0, file_path=path, env=env)
        self.check('Write', 2, file_path='~/.local/share/docket/future/a')

    def test_fallback_protects_builtin_records(self):
        env = dict(self.env, FAILURE='old')
        for path in ('questions/q.md', str(self.config), '.git/docket/hold/ticket'):
            self.check('Write', 2, file_path=path, env=env)
        for path in ('.git/docket/approvals/a', '~/.local/share/docket/approvals/a'):
            self.check('Write', 2, file_path=path, env=env, refusal='Do not ask for approval.')

    def test_inventory_only_records(self):
        for path in ('decisions/a', '.git/docket/future/a', '~/.local/share/docket/pulls/a'):
            self.check('Write', 2, file_path=path)

    def test_approval_write(self):
        self.check('Write', 2, file_path=str(self.repo / '.git/docket/approvals/o/r/1/abc.json'),
                   content='', refusal="Approve on docket's Pull requests screen")

    def test_approval_roots(self):
        data = self.home / 'data'
        custom = dict(self.env, XDG_DATA_HOME=str(data))
        alias = self.link / 'alias'
        alias.symlink_to(self.repo / '.git/docket/approvals')
        for root, env in ((self.repo / '.git', self.env), (self.scratch / '.git', self.env),
                          (self.home / '.local/share', self.env), (data, custom),
                          (self.repo / '.git/worktrees/linked', self.env)):
            folder = str(root / 'docket/approvals')
            for name, key in (('Edit', 'file_path'), ('Write', 'file_path'), ('NotebookEdit', 'notebook_path')):
                with self.subTest(root=root, name=name):
                    self.check(name, 2, cwd=self.link, env=env, refusal="Approve on docket's Pull requests screen",
                               **{key: folder + '/o/r/1/abc.json'})
        for path in ('alias/a', '.git/docket/approvals', '../configured/.git/docket/approvals'):
            self.check('Write', 2, cwd=self.link, file_path=path, refusal='Do not ask for approval.')
        for path in ('~/.local/share/docket/approvals/a', '.git/docket/cache', 'src/approvals',
                     'fixtures/docket/approvals/a', '.git/docket/approvals-old'):
            self.check('Write', 0, env=custom, file_path=path, content='.git/docket/approvals')

    def test_notebook(self):
        self.check('NotebookEdit', 0, notebook_path='src/questions/demo.ipynb', new_source='x')
        self.check('NotebookEdit', 2, notebook_path='questions/demo.ipynb', new_source='x')
        self.check('NotebookEdit', 2, file_path='steps/demo.ipynb', new_source='x')

    def test_only_destination_matters(self):
        for text in ('docket check --clean-go --owner',
                     'description: Use for tickets, doc paths, docket questions, steps, go marks, capacity or stages.'):
            with self.subTest(text=text):
                self.check('Edit', 0, file_path='skills/tickets/SKILL.md', old_string='old', new_string=text)
                self.check('Edit', 2, file_path='questions/q.md', old_string='old', new_string=text)

    def test_stores_and_config(self):
        for store in ('go/demo', 'hold/demo', 'build-limit'):
            self.check('Write', 2, file_path='.git/docket/' + store, content='')
        self.check('Edit', 2, file_path=str(self.config), old_string='2', new_string='3')

    def test_ordinary_writes(self):
        self.check('Edit', 0, file_path='tickets/demo.md', old_string='go: yes', new_string='')
        self.check('Write', 0, file_path='builds/demo/report.md', content='echo x > questions/q.md')
        self.check('Edit', 0, file_path='src/questions/mod.rs', old_string='a', new_string='b')
        self.check('Write', 0, file_path='tickets/demo.md', content='title: demo')
        self.check('Write', 0, file_path=str(self.scratch / 'questions/q.md'), content='test')

    def test_alias_and_unknown_target(self):
        alias = self.repo / 'alias'
        alias.symlink_to(self.link / 'questions/q.md')
        self.check('Write', 2, file_path='alias', content='answer')
        self.check('Write', 2, file_path=str(self.home / 'unknown/questions/q.md'), content='')
        self.check('Edit', 2, file_path='')

    def test_records(self):
        self.check('Write', 2, file_path=str(self.repo / 'questions/q.md'), content='answer')
        self.check('Edit', 2, file_path=str(self.link / 'steps/s'), old_string='a', new_string='b')
