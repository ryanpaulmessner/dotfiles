"""Exercise Claude PreToolUse payloads against disposable Git checkouts."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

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
        cls.config = cls.home / '.config/docket/config.toml'
        cls.config.parent.mkdir(parents=True)
        cls.config.write_text('repos = ["~/configured"]\n')
        for cmd in (['init', '-q', cls.repo], ['init', '-q', cls.scratch],
                    ['-C', cls.repo, '-c', 'user.name=test', '-c', 'user.email=test@example.org',
                     'commit', '-q', '--allow-empty', '-m', 'init'],
                    ['-C', cls.repo, 'worktree', 'add', '-q', '--detach', cls.link]):
            subprocess.run(['git', *cmd], env=cls.env, check=True)

    def check(self, name, code, **fields):
        payload = {'hook_event_name': 'PreToolUse', 'cwd': str(self.repo),
                   'tool_name': name, 'tool_input': fields}
        result = subprocess.run([sys.executable, '-I', HOOK], cwd=self.scratch, env=self.env, text=True,
                                capture_output=True, input=json.dumps(payload))
        self.assertEqual(result.returncode, code, result.stderr)
        if code:
            self.assertIn('ask the owner through a docket question', result.stderr)
        else:
            self.assertEqual(result.stderr, '')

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
