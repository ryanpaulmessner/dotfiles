import json
import os
import re
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
FRAGMENT = json.loads((ROOT / 'agents/claude-hooks.json').read_text())


class Registration(unittest.TestCase):
    def setUp(self):
        home = tempfile.TemporaryDirectory()
        self.addCleanup(home.cleanup)
        self.home = Path(home.name)
        self.path = self.home / '.claude/settings.json'
        self.path.parent.mkdir()
        self.link = self.path.parent / 'hooks'
        self.link.symlink_to(ROOT / 'agents/claude-hooks')

    def invoke(self, *args, success=True):
        run = subprocess.run([sys.executable, ROOT / 'scripts/claude-hooks.py', *args],
                             env=dict(os.environ, HOME=str(self.home)), text=True, capture_output=True)
        self.assertEqual(run.returncode == 0, success, run.stderr)
        return run.stdout

    def test_owner_settings(self):
        owner = {'tui': {'key': True}, 'theme': 'dark', 'autoMode': {}}
        self.path.write_text(json.dumps(owner))
        self.invoke()
        result = json.loads(self.path.read_text())
        self.assertEqual(list(result), [*owner, 'hooks'])
        self.assertEqual(result, {**owner, **FRAGMENT})

    def test_shared_groups_and_duplicates(self):
        bash = FRAGMENT['hooks']['PreToolUse'][0]
        stale = dict(bash['hooks'][0], timeout=2)
        foreign = {'type': 'command', 'command': 'echo block-dangerous-shell.sh'}
        other = {'matcher': 'Edit', 'hooks': [foreign]}
        mixed = {'matcher': 'Bash', 'hooks': [stale, foreign]}
        before = {'PreToolUse': [other, mixed, bash], 'Stop': FRAGMENT['hooks']['Stop'],
                  'SessionStart': [{'hooks': [foreign]}]}
        self.path.write_text(json.dumps({'hooks': before}))
        self.invoke('--check', success=False)
        self.assertEqual(json.loads(self.path.read_text())['hooks'], before)
        self.assertIn('PreToolUse', self.invoke())
        expected = [other, dict(mixed, hooks=[foreign]), *FRAGMENT['hooks']['PreToolUse']]
        self.assertEqual(json.loads(self.path.read_text())['hooks'], dict(before, PreToolUse=expected))
        self.invoke('--check')

    def test_file_tool_registration(self):
        self.invoke()
        groups = json.loads(self.path.read_text())['hooks']['PreToolUse']
        command = 'python3 -I "$HOME/.claude/hooks/block-file-write.py"'
        for name in ('Edit', 'Write', 'NotebookEdit', 'Bash', 'Read', 'MultiEdit', 'mcp__files__Write'):
            with self.subTest(name=name):
                matches = [hook for group in groups if re.search(group['matcher'], name)
                           for hook in group['hooks'] if hook['command'] == command]
                expected = [{'type': 'command', 'command': command, 'timeout': 15, 'onFailure': 'block'}]
                self.assertEqual(matches, expected if name in ('Edit', 'Write', 'NotebookEdit') else [])

    def test_already_current(self):
        original = json.dumps(FRAGMENT)
        self.path.write_text(original)
        self.invoke()
        self.assertEqual(self.path.read_text(), original)

    def test_invalid_settings_untouched(self):
        for data in ('{', '{"hooks": []}', '{"theme": 1, "theme": 2}'):
            self.path.write_text(data)
            self.invoke(success=False)
            self.assertEqual(self.path.read_text(), data)

    def test_missing_shfmt_blocks_registration_and_doctor(self):
        (self.home / 'jq').symlink_to(sys.executable)
        for args in ([], ['--check']):
            if args:
                self.path.write_text(json.dumps(FRAGMENT))
            result = subprocess.run([sys.executable, ROOT / 'scripts/claude-hooks.py', *args],
                                    env=dict(HOME=str(self.home), PATH=str(self.home)),
                                    capture_output=True, text=True)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn('install shfmt first', result.stderr)
            self.assertEqual(self.path.exists(), bool(args))

    def test_missing_scripts(self):
        self.link.unlink()
        self.invoke(success=False)
        self.assertFalse(self.path.exists())

    def test_empty_file(self):
        self.path.touch()
        self.invoke()
        self.assertEqual(json.loads(self.path.read_text()), FRAGMENT)

    def test_missing_registration_check_is_read_only(self):
        self.invoke('--check', success=False)
        self.assertFalse(self.path.exists())

    def test_first_install(self):
        self.invoke()
        self.assertTrue(self.path.exists())
        self.assertEqual(json.loads(self.path.read_text()), FRAGMENT)


if __name__ == '__main__':
    unittest.main()
