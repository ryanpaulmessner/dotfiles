"""Tests for scripts/codex-hooks.py at its command-line seam, against a scratch HOME and a fake Codex app server."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / 'scripts/codex-hooks.py'
FRAGMENT = json.loads((ROOT / 'agents/codex-hooks.json').read_text())
COMMANDS = [hook['command'] for group in FRAGMENT['hooks']['PreToolUse'] for hook in group['hooks']]

# Speaks the slice of `codex app-server` the script uses: initialize, hooks/list and config/value/write.
# Trust lives in fake-state.json; every write is appended to writes.log.
FAKE_CODEX = r'''#!/usr/bin/env python3
import hashlib, json, os, re, sys
from pathlib import Path
if sys.argv[1:] != ['app-server']:
    sys.exit('fake codex: unexpected ' + ' '.join(sys.argv[1:]))
home = Path(os.environ['CODEX_HOME'])
state_file = home / 'fake-state.json'
def snake(name):
    return re.sub(r'(?<!^)([A-Z])', r'_\1', name).lower()
def camel(name):
    return name[0].lower() + name[1:]
def listing():
    state = json.loads(state_file.read_text()) if state_file.exists() else {}
    path = home / 'hooks.json'
    hooks = []
    data = json.loads(path.read_text() or '{}') if path.exists() else {}
    for event, groups in data.get('hooks', {}).items():
        for g, group in enumerate(groups):
            for h, hook in enumerate(group['hooks']):
                key = f'{path}:{snake(event)}:{g}:{h}'
                current = 'sha256:' + hashlib.sha256(json.dumps([event, hook], sort_keys=True).encode()).hexdigest()
                entry = state.get(key, {})
                trusted = entry.get('trusted_hash')
                status = 'untrusted' if trusted is None else 'trusted' if trusted == current else 'modified'
                hooks.append(dict(key=key, eventName=camel(event), command=hook['command'],
                                  matcher=group.get('matcher'), timeoutSec=hook.get('timeout', 600),
                                  sourcePath=str(path), source='user', enabled=entry.get('enabled', True),
                                  isManaged=False, currentHash=current, trustStatus=status))
    return {'data': [{'cwd': os.getcwd(), 'hooks': hooks, 'warnings': [], 'errors': []}]}
for line in sys.stdin:
    msg = json.loads(line)
    if 'id' not in msg:
        continue
    method, params = msg['method'], msg.get('params', {})
    print(json.dumps({'method': 'some/notification', 'params': {}}), flush=True)
    if method == 'initialize':
        result = {'userAgent': 'fake'}
    elif method == 'hooks/list':
        result = listing()
    elif method == 'config/value/write':
        match = re.fullmatch(r'hooks\.state\."([^"]+)"\.trusted_hash', params['keyPath'])
        state = json.loads(state_file.read_text()) if state_file.exists() else {}
        state.setdefault(match.group(1), {})['trusted_hash'] = params['value']
        state_file.write_text(json.dumps(state))
        with open(home / 'writes.log', 'a') as log:
            log.write(json.dumps(params) + '\n')
        result = {'status': 'ok'}
    else:
        print(json.dumps({'id': msg['id'], 'error': {'code': -32601, 'message': method}}), flush=True)
        continue
    print(json.dumps({'id': msg['id'], 'result': result}), flush=True)
'''


class Registration(unittest.TestCase):
    def setUp(self):
        home = tempfile.TemporaryDirectory()
        self.addCleanup(home.cleanup)
        self.home = Path(home.name)
        self.codex = self.home / '.codex'
        self.codex.mkdir()
        self.path = self.codex / 'hooks.json'
        (self.home / '.claude').mkdir()
        self.link = self.home / '.claude/hooks'
        self.link.symlink_to(ROOT / 'agents/claude-hooks')
        self.bin = self.home / 'bin'
        self.bin.mkdir()
        fake = self.bin / 'codex'
        fake.write_text(FAKE_CODEX.replace('/usr/bin/env python3', sys.executable, 1))
        fake.chmod(0o755)
        self.env = {k: v for k, v in os.environ.items() if not k.startswith(('CODEX_', 'GIT_'))}
        self.env.update(HOME=str(self.home), PATH=f'{self.bin}:{os.environ["PATH"]}')

    def invoke(self, *args, success=True, env=None):
        run = subprocess.run([sys.executable, SCRIPT, *args], env=env or self.env, text=True, capture_output=True)
        self.assertEqual(run.returncode == 0, success, run.stdout + run.stderr)
        return run

    def hooks(self):
        return json.loads(self.path.read_text())['hooks']

    def writes(self):
        log = self.codex / 'writes.log'
        return [json.loads(line) for line in log.read_text().splitlines()] if log.exists() else []

    def trusted(self):
        state = self.codex / 'fake-state.json'
        return json.loads(state.read_text()) if state.exists() else {}

    # Seam 1: registration
    def test_first_install_registers_and_trusts_fragment(self):
        self.invoke()
        self.assertEqual(json.loads(self.path.read_text()), FRAGMENT)
        keys = [f'{self.path}:pre_tool_use:0:{h}' for h in range(len(COMMANDS))]
        self.assertEqual([w['keyPath'] for w in self.writes()],
                         [f'hooks.state."{key}".trusted_hash' for key in keys])
        self.assertEqual(sorted(self.trusted()), sorted(keys))
        self.assertIn('Codex hooks: current', self.invoke('--check').stdout)

    def test_local_policies_use_the_separate_link(self):
        self.link.unlink()
        self.link.mkdir()
        local = self.link / 'block-dangerous-shell.sh'
        local.write_text('local policy')
        self.assertIn('cannot run', self.invoke(success=False).stderr)
        self.assertFalse(self.path.exists())
        (self.link.parent / 'docket-hooks').symlink_to(ROOT / 'agents/claude-hooks')
        self.invoke()
        expected = json.loads(json.dumps(FRAGMENT).replace('/.claude/hooks/', '/.claude/docket-hooks/'))
        self.assertEqual(json.loads(self.path.read_text()), expected)
        self.assertEqual(len(self.trusted()), len(COMMANDS))
        self.assertIn('Codex hooks: current', self.invoke('--check').stdout)
        self.assertEqual(local.read_text(), 'local policy')

    def test_empty_file(self):
        self.path.touch()
        self.invoke()
        self.assertEqual(json.loads(self.path.read_text()), FRAGMENT)

    def test_other_user_hooks_kept_and_not_trusted(self):
        foreign = {'type': 'command', 'command': 'bd codex-hook SessionStart'}
        bash_foreign = {'type': 'command', 'command': 'echo block-dangerous-shell.sh'}
        before = {'description': 'mine', 'hooks': {
            'SessionStart': [{'matcher': 'startup', 'hooks': [foreign]}],
            'PreToolUse': [{'matcher': '^Bash$', 'hooks': [bash_foreign]}]}}
        self.path.write_text(json.dumps(before))
        self.invoke()
        after = json.loads(self.path.read_text())
        self.assertEqual(after['description'], 'mine')
        self.assertEqual(after['hooks']['SessionStart'], before['hooks']['SessionStart'])
        self.assertEqual(after['hooks']['PreToolUse'],
                         [*before['hooks']['PreToolUse'], *FRAGMENT['hooks']['PreToolUse']])
        self.assertEqual(sorted(self.trusted()), [f'{self.path}:pre_tool_use:1:0', f'{self.path}:pre_tool_use:1:1'])
        self.invoke('--check')

    def test_stale_copies_replaced(self):
        stale = dict(FRAGMENT['hooks']['PreToolUse'][0]['hooks'][0], timeout=2)
        other = {'type': 'command', 'command': 'echo keep'}
        self.path.write_text(json.dumps({'hooks': {'PreToolUse': [{'matcher': 'Bash', 'hooks': [stale, other]}]}}))
        self.invoke()
        self.assertEqual(self.hooks()['PreToolUse'],
                         [{'matcher': 'Bash', 'hooks': [other]}, *FRAGMENT['hooks']['PreToolUse']])

    def test_codex_home_honoured(self):
        alt = self.home / 'account'
        alt.mkdir()
        self.invoke(env=dict(self.env, CODEX_HOME=str(alt)))
        self.assertEqual(json.loads((alt / 'hooks.json').read_text()), FRAGMENT)
        self.assertFalse(self.path.exists())

    # Seam 2: idempotence and drift
    def test_second_run_changes_nothing(self):
        self.invoke()
        before, writes = self.path.read_bytes(), len(self.writes())
        self.assertIn('Codex hooks: current', self.invoke().stdout)
        self.assertEqual(self.path.read_bytes(), before)
        self.assertEqual(len(self.writes()), writes)

    def test_check_reports_removed_entry(self):
        self.invoke()
        data = json.loads(self.path.read_text())
        data['hooks']['PreToolUse'][0]['hooks'].pop()
        self.path.write_text(json.dumps(data))
        snapshot = self.path.read_text()
        run = self.invoke('--check', success=False)
        self.assertIn('task codex:hooks', run.stderr)
        self.assertEqual(self.path.read_text(), snapshot)

    def test_check_reports_changed_entry(self):
        self.invoke()
        data = json.loads(self.path.read_text())
        data['hooks']['PreToolUse'][0]['hooks'][0]['timeout'] = 600
        self.path.write_text(json.dumps(data))
        self.invoke('--check', success=False)

    def test_check_missing_file_is_read_only(self):
        self.invoke('--check', success=False)
        self.assertFalse(self.path.exists())

    def test_check_untrusted_does_not_trust(self):
        self.path.write_text(json.dumps(FRAGMENT))
        run = self.invoke('--check', success=False)
        self.assertIn('untrusted', run.stderr)
        self.assertEqual(self.writes(), [])

    def test_check_modified_trust(self):
        self.invoke()
        state = self.trusted()
        for entry in state.values():
            entry['trusted_hash'] = 'sha256:old'
        (self.codex / 'fake-state.json').write_text(json.dumps(state))
        self.assertIn('modified', self.invoke('--check', success=False).stderr)

    def test_check_disabled_hook(self):
        self.invoke()
        state = self.trusted()
        next(iter(state.values()))['enabled'] = False
        (self.codex / 'fake-state.json').write_text(json.dumps(state))
        self.assertIn('disabled', self.invoke('--check', success=False).stderr)

    def test_install_does_not_reenable_disabled_hook(self):
        self.invoke()
        state = self.trusted()
        next(iter(state.values()))['enabled'] = False
        (self.codex / 'fake-state.json').write_text(json.dumps(state))
        self.invoke(success=False)
        self.assertFalse(next(iter(self.trusted().values()))['enabled'])

    # Seam 3: the hooks must run, because Codex fails open when they can't
    def test_missing_scripts_fail(self):
        self.link.unlink()
        self.invoke(success=False)
        self.assertFalse(self.path.exists())
        self.path.write_text(json.dumps(FRAGMENT))
        self.assertIn('cannot run', self.invoke('--check', success=False).stderr)

    def test_unsupported_python_fails(self):
        for tool in ('bash', 'dirname', 'cat', 'jq', 'shfmt', 'grep', 'timeout'):
            (self.bin / tool).symlink_to(shutil.which(tool))
        python = self.bin / 'python3'
        python.write_text('#!/bin/sh\necho "Python 3.13.9"\n')
        python.chmod(0o755)
        env = dict(self.env, PATH=str(self.bin))
        self.invoke(success=False, env=env)
        self.assertFalse(self.path.exists())
        self.path.write_text(json.dumps(FRAGMENT))
        self.assertIn('Python 3.14', self.invoke('--check', success=False, env=env).stderr)

    def test_without_codex_nothing_to_guard(self):
        (self.bin / 'codex').unlink()
        env = dict(self.env, PATH=str(self.bin))
        for args in ([], ['--check']):
            self.assertIn('codex not found', self.invoke(*args, env=env).stdout)
        self.assertFalse(self.path.exists())

    def test_broken_app_server_fails(self):
        (self.bin / 'codex').write_text('#!/bin/sh\nexit 1\n')
        self.assertIn('app-server exited', self.invoke(success=False).stderr)
        self.assertIn('app-server exited', self.invoke('--check', success=False).stderr)

    def test_invalid_file_untouched(self):
        for data in ('{', '{"hooks": []}', '{"hooks": {}, "hooks": {}}'):
            self.path.write_text(data)
            self.invoke(success=False)
            self.assertEqual(self.path.read_text(), data)

    def test_symlink_refused(self):
        target = self.home / 'elsewhere.json'
        target.write_text('{}')
        self.path.symlink_to(target)
        self.invoke(success=False)
        self.assertEqual(target.read_text(), '{}')


if __name__ == '__main__':
    unittest.main()
