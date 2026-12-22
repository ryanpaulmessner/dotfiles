import json
import os
import re
import shutil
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
        self.declaration = self.home / '.config/docket/consumer-contract/guard-hook.json'

    def declare(self, text='{"version":1}\n'):
        self.declaration.parent.mkdir(parents=True, exist_ok=True)
        self.declaration.write_text(text)

    def invoke(self, *args, success=True):
        run = subprocess.run([sys.executable, ROOT / 'scripts/claude-hooks.py', *args],
                             env=dict(os.environ, HOME=str(self.home)), text=True, capture_output=True)
        self.assertEqual(run.returncode == 0, success, run.stderr)
        return run.stdout

    def old_python_env(self):
        for tool in ('bash', 'dirname', 'cat', 'jq', 'shfmt', 'grep'):
            (self.home / tool).symlink_to(shutil.which(tool))
        python = self.home / 'python3'
        python.write_text('#!/bin/sh\necho "Python 3.13.9"\n')
        python.chmod(0o755)
        return dict(HOME=str(self.home), PATH=str(self.home))

    def assert_python_refusal(self, result, status=2):
        self.assertEqual(result.returncode, status, result)
        self.assertEqual(result.stdout, '')
        self.assertRegex(result.stderr, r'^Guards need Python 3\.14.*task doctor.*\n$')

    def test_registration_and_doctor_require_python(self):
        env = self.old_python_env()
        for args in ([], ['--check']):
            result = subprocess.run([sys.executable, ROOT / 'scripts/claude-hooks.py', *args],
                                    env=env, capture_output=True, text=True)
            self.assert_python_refusal(result)
            self.assertFalse(self.path.exists())

    def test_doctor_with_missing_and_versioned_python(self):
        env = self.old_python_env()
        self.path.write_text(json.dumps(FRAGMENT))
        self.declare()

        def check():
            return subprocess.run([self.link / 'hook-python.sh', ROOT / 'scripts/claude-hooks.py', '--check'],
                                  env=env, capture_output=True, text=True)

        self.assert_python_refusal(check())
        python = self.home / 'python3'
        old = python.rename(self.home / 'old')
        self.assert_python_refusal(check())
        old.rename(python)
        versioned = self.home / 'python3.14'
        versioned.write_text('#!/bin/sh\nif [ "$2" = --version ]; then echo "Python 3.14.0"; exit; fi\n'
                             f'exec "{sys.executable}" "$@"\n')
        versioned.chmod(0o755)
        result = check()
        self.assertEqual(result.returncode, 0, result)
        self.assertEqual(result.stdout, 'Claude hooks: current\n')
        versioned.replace(python)
        self.assertEqual(check().returncode, 0)

    def test_registered_hooks_without_supported_python(self):
        env = self.old_python_env()
        self.check_hook_statuses(env)
        (self.home / 'python3').unlink()
        self.check_hook_statuses(env)

    def check_hook_statuses(self, env):
        for event, groups in FRAGMENT['hooks'].items():
            for group in groups:
                tool = 'Bash' if group.get('matcher') == 'Bash' else 'Write'
                payload = dict(hook_event_name=event, cwd=str(self.home), tool_name=tool,
                               tool_input=dict(command='echo ok', file_path='note'))
                for hook in group['hooks']:
                    with self.subTest(command=hook['command']):
                        result = subprocess.run(['/bin/sh', '-c', hook['command']], env=env,
                                                input=json.dumps(payload), capture_output=True, text=True)
                        self.assert_python_refusal(result, status=1 if event == 'Stop' else 2)

    def test_migrate_only_old_python_commands(self):
        foreign = {'type': 'command', 'command': 'python3 -I "other/block-file-write.py"'}
        old = [{'type': 'command', 'command': f'python3 -I "$HOME/.claude/hooks/{script}.py"'}
               for script in ('block-file-write', 'recorded-asks', 'stalled-go')]
        before = {'PreToolUse': [{'hooks': [old[0], foreign]}], 'Stop': [{'hooks': old[1:]}]}
        self.path.write_text(json.dumps({'hooks': before}))
        self.invoke()
        hooks = json.loads(self.path.read_text())['hooks']
        self.assertEqual(hooks['PreToolUse'], [{'hooks': [foreign]}, *FRAGMENT['hooks']['PreToolUse']])
        self.assertEqual(hooks['Stop'], FRAGMENT['hooks']['Stop'])
        self.invoke('--check')

    def test_alongside_local_hooks(self):
        self.link.unlink()
        self.link.mkdir()
        local = self.link / 'block-dangerous-shell.sh'
        local.write_text('local policy')
        side = self.link.parent / 'docket-hooks'
        command = {'type': 'command', 'command': '~/.claude/hooks/block-dangerous-shell.sh'}
        group = {'matcher': 'Bash', 'hooks': [command]}
        original = json.dumps({'hooks': {'PreToolUse': [group]}, 'theme': 'dark'})
        self.path.write_text(original)
        for target in (None, self.home):
            if target:
                side.symlink_to(target)
            self.invoke(success=False)
            self.assertEqual(self.path.read_text(), original)
        side.unlink()
        side.symlink_to(ROOT / 'agents/claude-hooks')
        self.invoke()
        expected = json.loads(json.dumps(FRAGMENT).replace('/.claude/hooks/', '/.claude/docket-hooks/'))
        expected['hooks']['PreToolUse'].insert(0, group)
        expected['theme'] = 'dark'
        self.assertEqual(json.loads(self.path.read_text()), expected)
        self.invoke('--check')
        self.invoke()
        self.assertEqual(json.loads(self.path.read_text()), expected)
        self.assertEqual(local.read_text(), 'local policy')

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
        command = '"$HOME/.claude/hooks/hook-python.sh" "$HOME/.claude/hooks/block-file-write.py"'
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
        (self.home / 'python3').symlink_to(sys.executable)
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
        self.assertFalse(self.declaration.exists())

    def test_contract_declaration(self):
        self.assertIn('declared version 1', self.invoke())
        self.assertEqual(json.loads(self.declaration.read_text()), {'version': 1})
        inode = self.declaration.stat().st_ino
        self.assertEqual(self.invoke(), 'Claude hooks: current\n')
        self.assertEqual(self.declaration.stat().st_ino, inode)
        self.invoke('--check')
        for text in (None, '', '{', '{"version":0}', '{"version":2}'):
            with self.subTest(text=text):
                self.declaration.unlink() if text is None else self.declare(text)
                self.invoke('--check', success=False)
                self.assertEqual(self.declaration.read_text() if self.declaration.exists() else None, text)
                self.invoke()
                self.invoke('--check')

    def test_contract_refuses_symlink(self):
        target = self.home / 'target'
        target.write_text('{"version":1}\n')
        self.declaration.parent.mkdir(parents=True)
        self.declaration.symlink_to(target)
        for args in ([], ['--check']):
            self.invoke(*args, success=False)
        self.assertTrue(self.declaration.is_symlink())

    def test_contract_needs_a_guard_that_reads_every_key(self):
        repo = self.home / 'repo'
        shutil.copytree(ROOT / 'agents', repo / 'agents', ignore=shutil.ignore_patterns('__pycache__'))
        (repo / 'scripts').mkdir()
        shutil.copy(ROOT / 'scripts/claude-hooks.py', repo / 'scripts')
        self.link.unlink()
        self.link.symlink_to(repo / 'agents/claude-hooks')
        guard = repo / 'agents/claude-hooks/docket-owner.py'
        source = guard.read_text()

        def install(*args):
            return subprocess.run([sys.executable, repo / 'scripts/claude-hooks.py', *args],
                                  env=dict(os.environ, HOME=str(self.home)), text=True, capture_output=True)

        # The guard before it learned Docket's project settings, and one that drops a listed folder.
        for old, new in ((", 'projects_local': 'projects.local.toml'}", '}'),
                         ('result[key] = name_list(result[key], pattern) | minimum', 'result[key] = minimum')):
            with self.subTest(new=new):
                self.assertEqual(source.count(old), 1)
                guard.write_text(source.replace(old, new))
                self.declare()
                self.path.write_text(json.dumps(FRAGMENT))
                result = install('--check')
                self.assertIn('cannot read Docket consumer contract', result.stderr)
                self.assertTrue(self.declaration.exists())
                self.path.unlink()
                self.assertNotEqual(install().returncode, 0)
                self.assertFalse(self.declaration.exists())
                self.assertEqual(json.loads(self.path.read_text()), FRAGMENT)
        guard.write_text(source)
        self.assertEqual(install().returncode, 0)
        self.assertTrue(self.declaration.exists())

    def test_empty_file(self):
        self.path.touch()
        self.invoke()
        self.assertEqual(json.loads(self.path.read_text()), FRAGMENT)

    def test_missing_registration_check_is_read_only(self):
        self.invoke('--check', success=False)
        self.assertFalse(self.path.exists())
        self.assertFalse(self.declaration.exists())

    def test_first_install(self):
        self.invoke()
        self.assertTrue(self.path.exists())
        self.assertEqual(json.loads(self.path.read_text()), FRAGMENT)


if __name__ == '__main__':
    unittest.main()
