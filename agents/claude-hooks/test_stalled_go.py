"""Replay Claude Stop events with isolated Git, Herdr and docket fixtures."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from test_roles import session

HOOK = Path(__file__).with_name('stalled-go.py').resolve()


class StalledGo(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.home = Path(tmp.name).resolve()
        self.repo = self.home / 'demo'
        self.env = dict(HOME=str(self.home), PATH=f'{self.home}:/usr/bin:/bin')
        subprocess.run(['git', 'init', '-q', self.repo], env=self.env, check=True)
        self.config = self.home / '.config/docket/config.toml'
        self.config.parent.mkdir(parents=True)
        self.config.write_text('repos = ["~/demo"]\n')
        self.tool('docket', '''case "$*" in
  'stalled --json') cat stalled.json ;;
  'coordinator --json') echo "$ROUTES" ;;
  *) exit 2 ;;
esac''')
        self.fixture('stalled')
        self.script = self.home / '.claude/skills/dispatch/scripts/go-state.py'
        self.script.parent.mkdir(parents=True)
        self.state()

    def state(self, *, hold=False, report=False, code=4):
        holds = [dict(id='demo-2', age_minutes=95, reason='waiting for logs')] if hold else []
        reports = [dict(id='demo-3', report='builds/demo-3/report.md')] if report else []
        data = dict(board='empty', go_outside_queue=[], stale_holds=holds, unreported=reports)
        (self.repo / 'state.json').write_text(json.dumps(data))
        self.script.with_name('helper.py').write_text("state = open('state.json').read()\n")
        self.script.write_text(f"from helper import state\nprint(state)\nraise SystemExit({code})\n")

    def test_installed_go_state(self):
        installed = Path.home() / self.script.relative_to(self.home)
        if not installed.is_file():
            self.skipTest('dispatch skills checkout not installed (go-state.py missing)')
        self.script.unlink()
        self.script.symlink_to(installed)
        self.fixture('held')
        self.tool('docket', '''case "$1" in
  stalled) cat stalled.json ;;
  hold) echo '{"demo-1":{"waits_on":"rescope","at":"2000-01-01T00:00:00Z","reason":"waiting for logs"}}' ;;
  ls|ready|question|step) echo '[]' ;;
  *) exit 2 ;;
esac''')
        out, err = self.stop()
        self.assertEqual(err, '')
        response = json.loads(out)
        self.assertEqual(response['decision'], 'block')
        self.assertIn('demo-1', response['reason'])
        self.assertIn('waiting for logs', response['reason'])

    def test_stale_hold(self):
        self.fixture('held')
        self.state(hold=True)
        nested = self.repo / 'src'
        nested.mkdir()
        out, err = self.stop(cwd=nested)
        self.assertEqual(err, '')
        self.assertTrue(out)
        response = json.loads(out)
        self.assertEqual(response['decision'], 'block')
        reason = response['reason'].lower()
        for text in ('demo-2', '95 minutes', 'waiting for logs', 'do it yourself',
                     'check the fact directly', 'release the hold', "owner's own answer",
                     'only to pass on information'):
            self.assertIn(text, reason)
        # A parked ticket must not turn into an informational step on the owner's board.
        self.assertNotIn('--waits-on owner', reason)
        self.assertEqual(self.stop(stop_hook_active=True), ('', ''))

    def test_unreported(self):
        self.fixture()
        self.state(report=True, code=3)
        out, err = self.stop()
        self.assertEqual(err, '')
        self.assertTrue(out)
        response = json.loads(out)
        self.assertEqual(response['decision'], 'block')
        for text in ('demo-3', 'builds/demo-3/report.md', 'read', 'review the build'):
            self.assertIn(text, response['reason'].lower())

    def test_one_block_for_all_findings(self):
        self.state(hold=True, report=True, code=0)
        out, err = self.stop()
        self.assertEqual(err, '')
        reason = json.loads(out)['reason']
        for text in ('demo-1', 'demo-2', 'demo-3'):
            self.assertIn(text, reason)

    def global_session(self, terminal='test'):
        session(self.home, self.repo, self.env, 'global-coordinator', terminal)
        self.env.update(XDG_STATE_HOME=str(self.home / 'state'),
                        ROUTES=json.dumps({str(self.repo): dict(source='covered', global_address=terminal)}))

    def test_global_blocks_once_per_stalled_set(self):
        self.global_session()
        self.assertIn('demo-1', self.stop()[0])
        self.assertEqual(self.stop(), ('', ''))
        self.fixture('stalled', 'stalled')
        self.assertIn('demo-2', self.stop()[0])
        self.assertEqual(self.stop(), ('', ''))

    def test_global_changed_hold_or_report_not_age(self):
        self.global_session()
        self.state(hold=True, report=True)
        self.assertIn('95 minutes', self.stop()[0])
        path = self.repo / 'state.json'
        for old, new, changed in [('95', '96', False), ('logs', 'feedback', True),
                                  ('report.md', 'another.md', True)]:
            path.write_text(path.read_text().replace(old, new))
            if changed:
                self.assertIn(new, self.stop()[0])
            self.assertEqual(self.stop(), ('', ''))

    def test_global_empty_resets_notice(self):
        self.global_session()
        self.assertIn('demo-1', self.stop()[0])
        self.fixture()
        self.assertEqual(self.stop(), ('', ''))
        self.fixture('stalled')
        self.assertIn('demo-1', self.stop()[0])

    def test_global_partial_probe_preserves_notice(self):
        self.global_session()
        self.state(report=True)
        self.assertIn('demo-3', self.stop()[0])
        self.state(code=2)
        out, err = self.stop()
        self.assertIn('demo-1', out)
        self.assertIn('go-state', err)
        self.state(report=True)
        self.assertEqual(self.stop(), ('', ''))

    def test_global_malformed_stalled_ids_preserve_notice(self):
        self.global_session()
        self.assertIn('demo-1', self.stop()[0])
        self.fixture('stalled', 'stalled')
        path = self.repo / 'stalled.json'
        data = json.loads(path.read_text())
        data['tickets'][1]['id'] = None
        path.write_text(json.dumps(data))
        self.assertIn('unavailable', self.stop()[1])
        self.fixture('stalled')
        self.assertEqual(self.stop(), ('', ''))

    def test_global_notice_distinguishes_same_named_repos(self):
        self.global_session()
        self.assertIn('demo-1', self.stop()[0])
        other = self.home / 'other/demo'
        other.parent.mkdir()
        self.repo.rename(other)
        self.repo = other
        self.global_session()
        self.assertIn('demo-1', self.stop()[0])
        self.assertEqual(self.stop(), ('', ''))

    def test_global_notice_per_terminal(self):
        for terminal in ('test', 'other'):
            self.global_session(terminal)
            self.assertIn('demo-1', self.stop()[0])
        self.global_session()
        self.assertEqual(self.stop(), ('', ''))

    def test_global_corrupt_state_replaced(self):
        self.global_session()
        self.assertIn('demo-1', self.stop()[0])
        saved, = (self.home / 'state/claude-hooks/stalled-go').iterdir()
        saved.write_bytes(b'\xff')
        self.assertIn('demo-1', self.stop()[0])
        self.assertEqual(self.stop(), ('', ''))

    def test_global_unwritable_state_retries_then_recovers(self):
        self.global_session()
        state = self.home / 'state'
        state.touch()
        out, err = self.stop()
        self.assertIn('demo-1', out)
        self.assertIn('state unavailable', err)
        self.assertEqual(self.stop(stop_hook_active=True), ('', ''))
        state.unlink()
        self.assertIn('demo-1', self.stop()[0])
        self.assertEqual(self.stop(), ('', ''))

    def test_global_dispatch(self):
        self.fixture()
        self.state(hold=True, report=True)
        session(self.home, self.repo, self.env, 'global-coordinator')
        self.env['ROUTES'] = json.dumps({
            str(self.repo): dict(source='covered', global_address='test'),
            str(self.home): dict(source='covered', global_address='other'),
        })
        out, err = self.stop(cwd=self.home)
        self.assertEqual(err, '')
        reason = json.loads(out)['reason']
        for text in ('demo: demo-2', 'demo: demo-3', 'Notify the owner once', 'repo coordinator'):
            self.assertIn(text, reason)

    def test_dispatch_unavailable(self):
        self.fixture()
        for script in ('raise SystemExit(1)', '', 'print("bad")', 'print("{}")',
                       'print(\'{"stale_holds": [{}], "unreported": []}\')',
                       'import time; time.sleep(10)', None):
            with self.subTest(script=script):
                if script is None:
                    self.script.unlink()
                else:
                    self.script.write_text(script)
                out, err = self.stop()
                self.assertEqual(out, '')
                self.assertEqual(len(err.splitlines()), 1)
                self.assertIn('go-state', err)

    def test_dispatch_failure_preserves_stalled(self):
        self.state(hold=True, code=2)
        out, err = self.stop()
        self.assertIn('go-state', err)
        self.assertIn('demo-1', out)
        self.assertNotIn('demo-2', out)

    def test_stalled_failure_preserves_dispatch(self):
        self.state(report=True)
        for skipped in (True, False):
            with self.subTest(skipped=skipped):
                if skipped:
                    self.fixture('stalled', skipped=['terminals'])
                else:
                    self.tool('docket', 'exit 1')
                out, err = self.stop()
                self.assertEqual(len(err.splitlines()), 1)
                self.assertIn('demo-3', out)
                self.assertNotIn('demo-1', out)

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

    def test_waiting_for_slot_is_accounted(self):
        # Until docket-nwi.13, docket stalled can call a prepared ticket stalled while capacity queues it.
        self.fixture('stalled', 'stalled')
        self.capacity(waiting=[dict(ticket='demo-1', place=13)])
        out, err = self.stop()
        self.assertEqual(err, '')
        reason = json.loads(out)['reason']
        self.assertIn('demo-2', reason)
        self.assertNotIn('demo-1', reason)

    def capacity(self, **data):
        (self.repo / 'capacity.json').write_text(json.dumps(data))
        self.tool('docket', '''case "$*" in
  'stalled --json') cat stalled.json ;;
  'capacity --json') cat capacity.json ;;
  *) exit 2 ;;
esac''')

    def test_unexpired_grant_is_accounted(self):
        self.fixture('stalled', 'stalled')
        self.capacity(waiting=[], granted=[
            dict(ticket='demo-1', project='demo', job='new', slot='guaranteed',
                 at='2000-01-01T00:00:00Z', expires='2099-01-01T00:00:00Z'),
        ])
        out, err = self.stop()
        self.assertEqual(err, '')
        reason = json.loads(out)['reason']
        self.assertNotIn('demo-1', reason)
        self.assertIn('demo-2', reason)

    def test_only_unexpired_grants_are_accounted(self):
        self.fixture(*('stalled',) * 7)
        self.capacity(waiting=[dict(ticket='demo-7', place=13)], granted=[
            dict(ticket='demo-1', expires='2000-01-01T00:01:00Z'),
            dict(ticket='demo-2'),
            dict(ticket='demo-3', expires='not a timestamp'),
            dict(ticket='demo-4', expires=None),
            dict(ticket='demo-5', expires='2099-01-01T00:00:00'),
            dict(ticket='demo-6', expires='2099-01-01T00:00:00Z'),
        ])
        out, err = self.stop()
        self.assertEqual(err, '')
        reason = json.loads(out)['reason']
        self.assertEqual([i for i in range(1, 8) if f'demo-{i}:' in reason], [1, 2, 3, 4, 5])

    def test_unreadable_capacity_keeps_stalled(self):
        self.fixture('stalled', 'stalled')
        out, err = self.stop()  # The fixture's docket refuses capacity.
        self.assertEqual(err, '')
        reason = json.loads(out)['reason']
        self.assertIn('demo-1', reason)
        self.assertIn('demo-2', reason)

    def test_accounted(self):
        self.fixture('building', 'asked', 'held', 'in_review', 'blocked_by')
        self.assertEqual(self.stop(), ('', ''))

    def test_scope(self):
        self.assertEqual(self.stop(stop_hook_active=True), ('', ''))
        self.assertEqual(self.stop(agent_id='child'), ('', ''))
        self.assertEqual(self.stop(cwd=self.home), ('', ''))
        for labels in ({'role': 'build'}, {'ticket': 'demo-1'}, {}, {'role': 'owner-chat'}):
            session(self.home, self.repo, self.env, **labels)
            self.assertEqual(self.stop(), ('', ''))

    def initiatives(self, terminal, live):
        self.env.update(HC_TERMINAL_ID=terminal, LIVE=live)
        rows = [dict(address=t, state='live', cwd=str(self.repo)) for t in ['repo', *live]]
        self.env['HOLDERS'] = json.dumps(dict(terminals=rows))
        for row in rows:
            name = row['address']
            labels = dict(role='coordinator')
            if name != 'repo':
                labels['scope'] = name
            self.env[name] = json.dumps(dict(row, labels=labels))
        self.tool('hc', '''echo "hc $*" >> "$HOME/calls"
case "$*" in
  'ls --label role=coordinator --json') echo "$HOLDERS" ;;
  'get repo --json') echo "$repo" ;;
  'get A --json') echo "$A" ;;
  'get B --json') echo "$B" ;;
  *) exit 1 ;;
esac''')
        self.tool('docket', '''echo "docket $*" >> "$HOME/calls"
case "$*" in
  'stalled --json') cat all.json ;;
  'stalled --json --scope repo')
    case "$LIVE" in AB) cat empty.json ;; B) cat A.json ;; *) exit 1 ;; esac ;;
  'stalled --json --scope A') cat A.json ;;
  'stalled --json --scope B') cat B.json ;;
  *) exit 1 ;;
esac''')
        self.fixture('stalled', 'stalled')
        data = json.loads((self.repo / 'stalled.json').read_text())
        a, b = data['tickets']
        for name, tickets in [('all', [a, b]), ('empty', []), ('A', [a]), ('B', [b])]:
            (self.repo / f'{name}.json').write_text(json.dumps(dict(data, tickets=tickets)))
        self.state()
        self.script.write_text('''import os, sys
with open(os.environ['HOME'] + '/calls', 'a') as log:
    print('go-state.py', os.environ['HC_TERMINAL_ID'], sys.argv[1:], file=log)
''' + self.script.read_text())
        (self.home / 'calls').write_text('')

    def test_partition_stalled_work(self):
        for live, terminal, expected in [('AB', 'A', [1]), ('AB', 'B', [2]), ('AB', 'repo', []),
                                         ('B', 'B', [2]), ('B', 'repo', [1]), ('', 'repo', [1, 2])]:
            with self.subTest(live=live, terminal=terminal):
                self.initiatives(terminal, live)
                out, err = self.stop()
                self.assertEqual(err, '')
                if expected:
                    self.assertEqual(json.loads(out)['decision'], 'block')
                    self.assertEqual([i for i in (1, 2) if f'demo-{i}' in out], expected)
                else:
                    self.assertEqual(out, '')
                scope = f' --scope {terminal}' if live else ''
                self.assertCountEqual((self.home / 'calls').read_text().splitlines(), [
                    'hc ls --label role=coordinator --json', 'hc get repo --json',
                    *(f'hc get {t} --json' for t in live),
                    f'docket stalled --json{scope}', f'go-state.py {terminal} []',
                    *(['docket capacity --json'] if expected else [])])

    def test_no_unique_initiative_owner_keeps_unfiltered_query(self):
        self.initiatives('repo', 'AB')
        self.env['B'] = json.dumps(dict(json.loads(self.env['A']), address='B'))
        out, err = self.stop()
        self.assertEqual(err, '')
        self.assertIn('demo-1', out)
        self.assertIn('demo-2', out)
        self.assertIn('docket stalled --json', (self.home / 'calls').read_text().splitlines())

    def test_unreadable_peer_defers_to_docket_repo_scope(self):
        self.initiatives('repo', 'B')
        self.env['B'] = ''
        out, err = self.stop()
        self.assertIn('demo-1', out)
        self.assertNotIn('demo-2', out)
        self.assertIn('docket stalled --json --scope repo', (self.home / 'calls').read_text())

    def test_scoped_stop_repeats_and_keeps_partial_results(self):
        self.initiatives('A', 'AB')
        self.state(hold=True, report=True)
        for _ in range(2):
            out, err = self.stop()
            self.assertEqual(err, '')
            self.assertIn('demo-1', out)
            self.assertIn('waiting for logs', out)
            self.assertIn('report.md', out)
        self.state(code=1)
        out, err = self.stop()
        self.assertIn('go-state.py check unavailable', err)
        self.assertIn('demo-1', out)
        self.state(report=True)
        self.tool('docket', 'exit 1')
        out, err = self.stop()
        self.assertIn('docket stalled check unavailable', err)
        self.assertIn('report.md', out)

    def test_invalid_or_duplicate_scope_skips_stop(self):
        self.initiatives('A', 'AB')
        for scope, gap in [('B', 'conflict'), ('', 'unknown')]:
            row = json.loads(self.env['A'])
            row['labels']['scope'] = scope
            self.env['A'] = json.dumps(row)
            out, err = self.stop()
            self.assertEqual(out, '')
            self.assertIn(gap, err)

    def test_labelled_repo_blocks_every_stop(self):
        self.config.unlink()
        session(self.home, self.repo, self.env, 'coordinator')
        self.assertEqual(self.stop(stop_hook_active=True), ('', ''))
        for _ in range(2):
            self.assertIn('demo-1', self.stop()[0])

    def test_identity_gap(self):
        session(self.home, self.repo, self.env, 'coordinator')
        for gap in ('conflict', 'unknown'):
            if gap == 'unknown':
                self.env['SELF'] = 'fail'
            out, err = self.stop(cwd=self.home)
            self.assertEqual(out, '')
            self.assertIn(gap, err)

    def test_global_fallback_only(self):
        session(self.home, self.repo, self.env, 'global-coordinator')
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
        session(self.home, self.repo, self.env)
        self.config.write_text('repos = ["~/demo"]\ncoordinator = "test"\n')
        self.env['ROUTES'] = json.dumps({str(self.repo): dict(source='global', address='test')})
        self.assertIn('demo-1', self.stop(cwd=self.home)[0])
        session(self.home, self.repo, self.env, ticket='demo-1')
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
