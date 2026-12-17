"""Replay Claude Stop events against disposable checkouts and transcript files."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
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
        config.write_text('repos = ["~/repo"]\n')
        session(self.home, self.repo, self.env, 'coordinator')
        tool = self.home / 'docket'
        tool.write_text('#!/bin/sh\n[ "$*" = "question ls --json" ] && cat questions.json\n')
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
            response = json.loads(result.stdout)
            self.assertEqual(response['decision'], 'block')
            self.assertIn('docket question new', response['reason'])
        else:
            self.assertEqual(result.stdout, '')

    def test_coordinators_share_checkout_questions(self):
        (self.repo / 'questions.json').write_text(json.dumps([dict(id=QUESTION, status='open')]))
        for own, peer in [({}, dict(scope='A')), (dict(scope='A'), {})]:
            pair(self.home, self.repo, self.env, own, peer)
            self.stop(True)
            self.stop(False, f'{QUESTION}: {ASK}')

    def test_citation_must_be_open_here(self):
        text = f'Filed `{QUESTION}`.\n\n{ASK}'
        for status in ('answered', 'withdrawn', 'open'):
            (self.repo / 'questions.json').write_text(json.dumps([dict(id=QUESTION, status=status)]))
            self.stop(status != 'open', text)
        self.stop(True, text.replace('demo-q-', 'other-q-'))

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
