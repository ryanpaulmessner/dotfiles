"""Replay Claude Stop events against disposable checkouts and transcript files."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import time
import unittest

sys.dont_write_bytecode = True
from test_roles import pair, session

HOOK = Path(__file__).with_name('recorded-asks.py').resolve()
ASK = 'Create the link ~/.local/bin/coordinator-start pointing at the merged script?'
QUESTION = 'demo-q-0123456789abcdef'


def user(text):
    return {'type': 'user', 'message': {'content': text}}


def bash(command, error=False):
    return [{'type': 'assistant', 'message': {'content': [
        dict(type='tool_use', name='Bash', id='call', input={'command': command})]}},
        user([dict(type='tool_result', tool_use_id='call', is_error=error)])]


class RecordedAsks(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.home = Path(tmp.name)
        self.repo = self.home / 'repo'
        self.env = dict(HOME=tmp.name, PATH=f'{tmp.name}:/usr/bin:/bin', HC_TERMINAL_ID='test')
        subprocess.run(['git', 'init', '-q', self.repo], env=self.env, check=True)
        config = self.home / '.config/docket/config.toml'
        config.parent.mkdir(parents=True)
        self.config = config
        config.write_text('repos = ["~/repo"]\n')
        session(self.home, self.repo, self.env, 'coordinator')
        tool = self.home / 'docket'
        tool.write_text('''#!/bin/sh
[ "$1 $2 $4" = "question show --json" ] || exit 1
[ ! -f slow ] || exec sleep 6
[ ! -f busy ] || sleep 0.6
cat "$3.json"
''')
        tool.chmod(0o755)

    def stop(self, remind, text=ASK, events=(), cwd=None, gap=None, **fields):
        transcript = self.home / 'session.jsonl'
        transcript.write_text(''.join(json.dumps(event) + '\n' for event in [user('Next'), *events]))
        payload = dict(hook_event_name='Stop', cwd=str(cwd or self.repo), stop_hook_active=False,
                       transcript_path=str(transcript), last_assistant_message=text)
        result = subprocess.run([sys.executable, '-I', HOOK], env=self.env, cwd=self.home,
                                input=json.dumps(payload | fields), text=True, capture_output=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        if gap:
            self.assertIn(gap, result.stderr)
        else:
            self.assertEqual(result.stderr, '')
        if remind:
            self.assertTrue(result.stdout, 'missing Stop reminder')
            response = json.loads(result.stdout)
            self.assertEqual(response['decision'], 'block')
            self.assertIn('docket question new', response['reason'])
            return response['reason']
        else:
            self.assertEqual(result.stdout, '')

    def listed(self, *names):
        paths = [self.home / name for name in names]
        self.config.write_text('repos = ' + json.dumps(['~/' + name for name in names]))
        for path in paths:
            path.mkdir()
            (path / 'docket.toml').touch()
        return paths

    def test_local_reminder_for_listed_or_unreadable_config(self):
        original = ('File this ask with `docket question new` and cite the returned ID. '
                    'Continue working; do not wait in chat.')
        self.assertEqual(self.stop(True), original)
        self.config.write_text('repos = [')
        self.assertEqual(self.stop(True), original)
        self.stop(False, stop_hook_active=True)
        self.config.unlink()
        self.assertEqual(self.stop(True), original)
        self.stop(False, stop_hook_active=True)

    def test_no_destination_leaves_question_in_chat(self):
        self.listed()
        self.stop(False)
        self.config.write_text('repos = ["~/missing"]')
        self.stop(False)
        self.config.write_text('')
        self.stop(False)

    def test_owner_chat_names_first_usable_checkout(self):
        session(self.home, self.repo, self.env, 'owner-chat')
        missing, bare, first, second = self.listed('missing', 'bare', 'z project', 'alpha')
        missing.rename(self.home / 'moved')
        (bare / 'docket.toml').unlink()
        reason = self.stop(True)
        self.assertIn(str(first), reason)
        self.assertNotIn(str(second), reason)
        self.assertIn('not shown in Docket', reason)
        self.assertIn('title', reason)
        self.stop(False, stop_hook_active=True)

    def test_coordinators_share_checkout_questions(self):
        (self.repo / f'{QUESTION}.json').write_text(json.dumps(dict(id=QUESTION, status='open')))
        for own, peer in [({}, dict(scope='A')), (dict(scope='A'), {})]:
            pair(self.home, self.repo, self.env, own, peer)
            self.stop(True)
            self.stop(False, f'{QUESTION}: {ASK}')

    def test_unlisted_citation_checks_only_listed_questions(self):
        first, other = self.listed('first', 'other')
        text = f'{QUESTION}: {ASK}'
        question = dict(id=QUESTION, status='open')
        (first / f'{QUESTION}.json').write_text(json.dumps(question))
        self.stop(False, text)
        (first / f'{QUESTION}.json').write_text(json.dumps(question | dict(status='answered')))
        (self.repo / f'{QUESTION}.json').write_text(json.dumps(question))
        self.stop(True, text)
        (other / f'{QUESTION}.json').write_text(json.dumps(question))
        self.stop(False, text)

    def test_slow_checkouts_do_not_hide_a_later_open_question(self):
        *slow, other = self.listed('one', 'two', 'three', 'other')
        for path in slow:
            (path / 'slow').touch()
        (other / f'{QUESTION}.json').write_text(json.dumps(dict(id=QUESTION, status='open')))
        start = time.monotonic()
        self.stop(False, f'{QUESTION}: {ASK}')
        self.assertLess(time.monotonic() - start, 2.5)

    def test_busy_checkout_still_counts(self):
        slow, busy = self.listed('slow', 'busy')
        (slow / 'slow').touch()
        (busy / 'busy').touch()
        (busy / f'{QUESTION}.json').write_text(json.dumps(dict(id=QUESTION, status='open')))
        start = time.monotonic()
        self.stop(False, f'{QUESTION}: {ASK}')
        self.assertLess(time.monotonic() - start, 2.5)

    def test_resolved_citation_prefix(self):
        target, = self.listed('other')
        prefix = QUESTION[:15]
        result = target / f'{prefix}.json'
        result.write_text(json.dumps(dict(id=QUESTION, status='open')))
        self.stop(False, f'{prefix}: {ASK}')
        result.write_text(json.dumps(dict(id='other-q-12345678', status='open')))
        self.stop(True, f'{prefix}: {ASK}')

    def test_citation_must_be_open_here(self):
        text = f'Filed `{QUESTION}`.\n\n{ASK}'
        for status in ('answered', 'withdrawn', 'open'):
            (self.repo / f'{QUESTION}.json').write_text(json.dumps(dict(id=QUESTION, status=status)))
            self.stop(status != 'open', text)
        self.stop(True, text.replace('demo-q-', 'other-q-'))

    def test_plain_filing_in_unlisted_checkout_does_not_count(self):
        self.listed('visible')
        self.stop(True, events=bash('docket question new --ask "Go?"'))

    def test_filing_in_named_checkout_counts(self):
        first, _ = self.listed('z project', 'alpha')
        file = 'docket question new --ask "Go?"'
        command = f'cd "{first}" && {file}'
        self.stop(False, events=bash(command))
        self.stop(False, events=bash(f'cd ~/alpha && {file}'))
        self.stop(True, events=bash(command, error=True))
        self.stop(True, events=bash(f'cd ~/alpha && cd ~/repo && {file}'))
        self.stop(True, events=bash(f'(cd ~/alpha); {file}'))
        self.stop(True, events=bash(f'cd ~/alpha || {file}'))

    def test_only_successful_commands_this_turn(self):
        command = 'cd repo && docket question new --ticket demo-1 --ask "Go?"'
        self.stop(False, events=bash(command) + bash('git status'))
        self.stop(True, events=bash(command, error=True))
        self.stop(True, events=bash(command) + [user('What else?')])
        self.stop(True, events=bash('echo docket question new'))
        self.stop(True, events=bash('docket question new --help'))
        self.stop(False, events=bash('docket question new --ask "Go?"') + [dict(user('note'), isMeta=True)])

    def test_configurable_verbs(self):
        self.stop(True, events=bash('docket step new'))
        self.env['DOCKET_ASK_VERBS'] = 'question new,step new'
        self.stop(False, events=bash('docket step new'))

    def test_scope(self):
        self.stop(False, cwd=self.home, gap='conflict')
        self.stop(False, agent_id='worker')
        self.stop(False, hook_event_name='SubagentStop')
        session(self.home, self.repo, self.env, 'owner-chat')
        self.stop(True)
        linked = self.home / 'linked'
        for args in (['-c', 'user.name=test', '-c', 'user.email=test@example.org',
                      'commit', '-q', '--allow-empty', '-m', 'init'],
                     ['worktree', 'add', '-q', '--detach', linked]):
            subprocess.run(['git', *args], cwd=self.repo, env=self.env, check=True)
        self.stop(False, cwd=linked, gap='conflict')
        for labels in ({}, {'role': 'build'}, {'role': 'coordinator', 'ticket': 'demo-1'}):
            session(self.home, self.repo, self.env, **labels)
            self.stop(False)
        self.env['SELF'] = 'fail'
        self.stop(False, gap='unknown')

    def test_folder_without_herdr(self):
        del self.env['HC_TERMINAL_ID']
        subdir = self.repo / 'src'
        subdir.mkdir()
        self.stop(True, cwd=subdir)
        self.stop(False, cwd=self.home)

    def test_prose(self):
        for text in ['Why?\n\nDone.', '> Why?', '| Choice | Why?', '```\nWhy?', '“Why?”']:
            self.stop(False, text)
        self.stop(True, '**Proceed?**')

    def test_planted_ask_and_second_stop(self):
        self.stop(True)
        self.stop(False, stop_hook_active=True)


if __name__ == '__main__':
    unittest.main()
