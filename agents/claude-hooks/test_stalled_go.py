"""Replay Claude Stop events with isolated Git, Herdr and docket fixtures."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

HOOK = Path(__file__).with_name('stalled-go.py').resolve()


class StalledGo(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.home = Path(tmp.name).resolve()
        self.repo = self.home / 'demo'
        self.env = dict(HOME=str(self.home), PATH=f'{self.home}:/usr/bin:/bin', HC_TERMINAL_ID='test')
        subprocess.run(['git', 'init', '-q', self.repo], env=self.env, check=True)
        self.config = self.home / '.config/docket/config.toml'
        self.config.parent.mkdir(parents=True)
        self.config.write_text('repos = ["~/demo"]\n')
        self.tool('hc', 'echo "$LABELS"')
        self.tool('docket', '''case "$*" in
  'stalled --json') cat stalled.json ;;
  'coordinator --json') echo "$ROUTES" ;;
  *) exit 2 ;;
esac''')
        self.fixture('stalled')

    def tool(self, name, script):
        path = self.home / name
        path.write_text('#!/bin/sh\n' + script + '\n')
        path.chmod(0o755)

    def fixture(self, *kinds, skipped=None):
        tickets = [dict(id=f'demo-{i}', title=f'Task {i}', accounted=dict(kind=kind))
                   for i, kind in enumerate(kinds, 1)]
        (self.repo / 'stalled.json').write_text(json.dumps(dict(tickets=tickets, skipped=skipped or [])))

    def stop(self, cwd=None, **fields):
        event = dict(hook_event_name='Stop', cwd=str(cwd or self.repo), stop_hook_active=False)
        result = subprocess.run([sys.executable, '-I', '-B', HOOK], env=self.env, cwd=self.home,
                                input=json.dumps(event | fields), text=True, capture_output=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        return result.stdout, result.stderr

    def test_stalled(self):
        self.fixture('stalled', 'held', 'stalled')
        out, err = self.stop()
        self.assertEqual(err, '')
        response = json.loads(out)
        self.assertEqual(response['decision'], 'block')
        for text in ('demo-1', 'demo-3', 'launch', 'hold', 'reason', 'question', 'owner step'):
            self.assertIn(text, response['reason'].lower())
        self.assertNotIn('demo-2', response['reason'])

    def test_accounted(self):
        self.fixture('building', 'asked', 'held', 'in_review', 'blocked_by')
        self.assertEqual(self.stop(), ('', ''))

    def test_scope(self):
        self.assertEqual(self.stop(stop_hook_active=True), ('', ''))
        self.assertEqual(self.stop(agent_id='child'), ('', ''))
        self.assertEqual(self.stop(cwd=self.home), ('', ''))
        for labels in ({'role': 'build'}, {'ticket': 'demo-1'}):
            self.env['LABELS'] = json.dumps(dict(labels=labels))
            self.assertEqual(self.stop(), ('', ''))

    def test_labelled_repo(self):
        self.config.unlink()
        self.env['LABELS'] = json.dumps(dict(labels=dict(role='coordinator')))
        self.assertIn('demo-1', self.stop()[0])

    def test_global_fallback_only(self):
        self.env['LABELS'] = json.dumps(dict(labels=dict(role='global-coordinator')))
        self.env['ROUTES'] = json.dumps({
            'global': dict(source='global', address='test'),
            str(self.repo): dict(source='covered', global_address='test'),
            str(self.home / 'elsewhere'): dict(source='label', address='other'),
            str(self.home / 'another'): dict(source='covered', global_address='other'),
        })
        out, err = self.stop(cwd=self.home)
        self.assertEqual(err, '')
        self.assertIn('demo-1', json.loads(out)['reason'])
        self.assertIn('repo coordinator', out)

    def test_configured_global(self):
        self.config.write_text('repos = ["~/demo"]\ncoordinator = "test"\n')
        self.env['ROUTES'] = json.dumps({str(self.repo): dict(source='global', address='test')})
        self.assertIn('demo-1', self.stop(cwd=self.home)[0])
        self.env['LABELS'] = json.dumps(dict(labels=dict(ticket='demo-1')))
        self.assertEqual(self.stop(cwd=self.home), ('', ''))

    def test_untrusted(self):
        self.fixture('stalled', skipped=['terminals'])
        out, err = self.stop()
        self.assertEqual(out, '')
        self.assertIn('could not be trusted', err)
        self.assertEqual(len(err.splitlines()), 1)

    def test_unavailable(self):
        for script in ('exit 2', 'echo bad', 'exec sleep 10', None):
            with self.subTest(script=script):
                if script:
                    self.tool('docket', script)
                else:
                    (self.home / 'docket').unlink()
                    (self.home / 'git').symlink_to('/usr/bin/git')
                    self.env['PATH'] = str(self.home)
                out, err = self.stop()
                self.assertEqual(out, '')
                self.assertEqual(len(err.splitlines()), 1)
