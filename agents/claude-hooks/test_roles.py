"""Live role contract with disposable checkouts and a recording hc stand-in."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest
from unittest.mock import patch

import coordinator
from test_docket_owner import HOOK, stub_paths


def session(home, repo, env, role=None, terminal='test', **labels):
    if role:
        labels['role'] = role
    row = dict(address=terminal, state='live', cwd=str(repo), labels=labels)
    env.update(HC_TERMINAL_ID=terminal, SELF=json.dumps(row), ROLE=role or '',
               HOLDERS=json.dumps(dict(terminals=[dict(row, labels=None)])))
    hc = home / 'hc'
    hc.write_text('''#!/bin/sh
echo "$*" >> "$HOME/calls"
case "$*" in
  "get $HC_TERMINAL_ID --json")
    case "$SELF" in fail) exit 1 ;; slow) exec sleep 10 ;; esac
    echo "$SELF" ;;
  "ls --label role=$ROLE --json")
    case "$HOLDERS" in slow) exec sleep 10 ;; esac
    echo "$HOLDERS" ;;
  'get peer --json') echo "$PEER" ;;
  'get build --json') echo '{"address":"build","labels":{"ticket":"demo-1"}}' ;;
  'get loop --json') echo '{"address":"loop","labels":{"role":"coordinator"}}' ;;
  *) exit 1 ;;
esac
''')
    hc.chmod(0o755)


def pair(home, repo, env, own, peer):
    session(home, repo, env, 'coordinator', **own)
    other = dict(json.loads(env['SELF']), address='peer', labels=dict(role='coordinator', **peer))
    env['PEER'] = json.dumps(other)
    rows = json.loads(env['HOLDERS'])['terminals']
    env['HOLDERS'] = json.dumps(dict(terminals=rows + [dict(other, labels=None)]))


class RoleFixture(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.home = Path(tmp.name).resolve()
        self.repo = self.home / 'demo'
        self.env = dict(HOME=str(self.home), PATH=os.environ['PATH'],
                        MISE_DATA_DIR=os.getenv('MISE_DATA_DIR', str(Path.home() / '.local/share/mise')),
                        ASDF_DATA_DIR=os.getenv('ASDF_DATA_DIR', str(Path.home() / '.asdf')))
        stub_paths(self.home, self.env)
        subprocess.run(['git', 'init', '-q', self.repo], env=self.env, check=True)
        config = self.home / '.config/docket/config.toml'
        config.parent.mkdir(parents=True)
        config.write_text('repos = ["~/demo"]\n')
        self.calls = self.home / 'calls'
        session(self.home, self.repo, self.env, 'owner-chat')

    def other_checkouts(self):
        for args in (['init', '-q', self.home / 'other'],
                     ['-c', 'user.name=test', '-c', 'user.email=test@example.org',
                      'commit', '-q', '--allow-empty', '-m', 'init'],
                     ['worktree', 'add', '-q', '--detach', self.home / 'linked']):
            subprocess.run(['git', *args], cwd=self.repo, env=self.env, check=True)


class Identity(RoleFixture):
    def identify(self, cwd=None):
        with patch.dict(os.environ, self.env, clear=True):
            return coordinator.identity(cwd or self.repo)

    def test_unique_local_holder(self):
        for role in ('coordinator', 'owner-chat'):
            session(self.home, self.repo, self.env, role)
            rows = json.loads(self.env['HOLDERS'])['terminals']
            rows.extend([dict(rows[0], address='remote/t2'), dict(rows[0], address='t3', state='finished'),
                         dict(rows[0], address='t4', cwd=str(self.home))])
            self.env['HOLDERS'] = json.dumps(dict(terminals=rows))
            self.assertEqual(self.identify(), coordinator.Identity(role, self.repo))
            rows.append(dict(rows[0], address='t5'))
            self.env['HOLDERS'] = json.dumps(dict(terminals=rows))
            self.assertEqual(self.identify()[0], 'conflict')

    def test_scope_partitions_local_coordinators(self):
        a, b = dict(scope='A-1.2'), dict(scope='B')
        for own, peer in (({}, a), (a, {}), (a, b), (b, a), (a, a), ({}, {})):
            with self.subTest(own=own, peer=peer):
                pair(self.home, self.repo, self.env, own, peer)
                expected = 'conflict' if own == peer else 'coordinator'
                self.assertEqual(self.identify(), coordinator.Identity(expected, self.repo, own.get('scope')))

    def test_invalid_scope_and_build_precedence(self):
        for scope in ('', 'a b', 'a/b', 'A\n', None, 1, []):
            with self.subTest(scope=scope):
                session(self.home, self.repo, self.env, 'coordinator', scope=scope)
                self.assertEqual(self.identify()[0], 'unknown')
        session(self.home, self.repo, self.env, 'coordinator', scope='A', ticket='demo-1')
        self.assertEqual(self.identify()[0], 'none')

    def test_other_checkout_and_linked_worktree(self):
        self.other_checkouts()
        self.assertEqual(self.identify(self.home / 'other')[0], 'conflict')
        session(self.home, self.home / 'linked', self.env, 'coordinator')
        self.assertEqual(self.identify(self.home / 'linked')[0], 'conflict')

    def test_outside_herdr_only(self):
        del self.env['HC_TERMINAL_ID']
        self.assertEqual(self.identify(), coordinator.Identity('coordinator', self.repo))
        self.assertFalse(self.calls.exists())
        for labels in ({}, dict(role='build'), dict(role='coordinator', ticket='x'),
                       dict(role='owner-chat', scratch='1')):
            session(self.home, self.repo, self.env, **labels)
            self.assertEqual(self.identify(), coordinator.Identity('none'))
        self.assertNotIn('ls ', self.calls.read_text())

    def test_unavailable(self):
        for bad in ('fail', 'slow', '{}', 'null', 'bad', '{"state":"finished"}'):
            self.env['SELF'] = bad
            self.assertEqual(self.identify()[0], 'unknown')
        self.env['SELF'] = json.dumps(dict(address='test', state='live', labels={'role': []}))
        self.assertEqual(self.identify()[0], 'unknown')
        session(self.home, self.repo, self.env, 'coordinator')
        for bad in ('bad', '{"terminals":[]}'):
            self.env['HOLDERS'] = bad
            self.assertEqual(self.identify()[0], 'unknown')


REFUSAL = 'coordinator-only: write an instruction note on the ticket instead'
UNKNOWN = 'Herdr identity unknown: lookup timed out or failed; retry the command.'
SCOPED = 'Only the repo coordinator merges. Hand the approved pull request to it with a docket note.'
LISTED = (
    'launch.py prepare', 'python3 /tmp/launch.py fill', 'launch.py start',
    'launch.py round', 'launch.py design', 'launch.py go demo-1', 'launch.py restart demo-1',
    'COORDINATOR_HARNESS=codex python3 /tmp/launch.py go demo-1',
    'COORDINATOR_HARNESS=codex python3 /tmp/launch.py restart demo-1',
    'closeout.py publish', 'closeout.py retire',
    'python3 -B ./closeout.py records', 'closeout.py install', 'closeout.py regate demo-1',
    'hc run --bg true',
    'hc send --wait build hello', 'hc keys build enter', 'hc kill build', 'hc rm build',
    'docket hold demo-1', 'docket release demo-1', 'docket step create demo-1',
    'docket close demo-1', 'docket update demo-1 --status in_progress',
    'git push origin feat/demo-1:feat/demo-1', 'gh pr create', 'gh pr merge 1', 'gh pr edit 1',
)


@unittest.skipUnless(shutil.which('shfmt'), 'shell guard tests require shfmt')
class ShellRoles(RoleFixture):
    def check(self, command, blocked=False, refusal=REFUSAL):
        with self.subTest(command=command):
            payload = dict(cwd=str(self.repo), tool_input=dict(command=command))
            result = subprocess.run([HOOK], cwd=self.repo, env=self.env, text=True,
                                    capture_output=True, input=json.dumps(payload))
            self.assertEqual(result.returncode, 2 if blocked else 0, result.stderr)
            if blocked and refusal:
                self.assertEqual(result.stderr, f'BLOCKED: {refusal}\nCommand: {command}\n')

    def request(self, command="docket new title --owner-request 'text'"):
        self.check(command, True, "Only the owner's chat session can file an owner request. "
                   'File the ticket normally with docket new.')

    def test_request_requires_live_chat(self):
        del self.env['HC_TERMINAL_ID']
        self.request()
        self.assertFalse(self.calls.exists())
        for labels in ({}, dict(role='coordinator'), dict(role='global-coordinator'),
                       dict(ticket='demo-1'), dict(role='owner-chat', scratch='1')):
            with self.subTest(labels=labels):
                session(self.home, self.repo, self.env, **labels)
                self.request()
        session(self.home, self.repo, self.env, 'owner-chat')
        rows = json.loads(self.env['HOLDERS'])['terminals']
        self.env['HOLDERS'] = json.dumps(dict(terminals=[*rows, dict(rows[0], address='other')]))
        self.request()
        for state in ('fail', 'slow'):
            with self.subTest(state=state):
                self.env['SELF'] = state
                self.request()

    def test_request_requires_main_checkout(self):
        self.other_checkouts()
        for directory in ('other', 'linked'):
            self.repo = self.home / directory
            self.request()

    def test_request_forms(self):
        cmd = "docket new title --owner-request 'text'"
        for form in (cmd, "docket new --owner-request='text' title", "docket new --owner-request 'text' title",
                     "docket show demo-1 --owner-request='text'", 'command ' + cmd, 'env A=b ' + cmd,
                     '/bin/' + cmd, f'bash -c "{cmd}"', f'echo $({cmd})', 'true && ' + cmd, 'true; ' + cmd,
                     "docket new title --own'er-request' text", "docket new title --body '--owner-request' text"):
            session(self.home, self.repo, self.env, 'coordinator')
            self.request(form)
            session(self.home, self.repo, self.env, 'owner-chat')
            self.check(form)

    def test_request_ambiguous(self):
        for command in ('flags=--owner-request; docket new title $flags',
                        'flags=--owner-request; bash -c "docket new title $flags"',
                        'docket new title --${flag:-owner-request} text',
                        'docket new title "$(echo --owner-request)" text',
                        'set -- --owner-request text; docket new title "$@"',
                        'echo --owner-request | xargs docket new title'):
            self.check(command)
            session(self.home, self.repo, self.env, 'coordinator')
            self.request(command)
            session(self.home, self.repo, self.env, 'owner-chat')
        self.check("docket new --owner-request '", True, None)
        self.check('docket new title $flags')

    def test_request_data(self):
        session(self.home, self.repo, self.env, 'coordinator')
        for command in ("docket note demo-1 'use --owner-request here'", "docket new title --body='--owner-request'",
                        "docket new title --body 'use --owner-request' $flags", "docket close demo-1 --reason 'use --owner-request'",
                        "cat <<'END'\ndocket new title --owner-request text\nEND"):
            self.check(command)
        session(self.home, self.repo, self.env, 'owner-chat')
        self.check("docket new title --body \"$proposal\" --owner-request 'mention --owner and .git/docket'")
        self.check("docket new title --owner-request='$(docket go demo-1 --owner)'")
        for flag in ('--owner', '--ryan', '--principal'):
            self.check(f'docket new title --owner-request text {flag}', True,
                       'Owner action or unclear target: ask the owner through a docket question.')

    def test_request_data_cannot_hide_writes(self):
        self.check("env touch -- docket --owner-request '.git/docket/approvals/demo'; echo $(true)", True, None)

    def test_coordinator_listing_timeout(self):
        session(self.home, self.repo, self.env, 'coordinator')
        self.env['HOLDERS'] = 'slow'
        self.check('docket hold demo-1', True, UNKNOWN)

    def test_restricted(self):
        for state in ('owner-chat', 'conflict', 'unknown'):
            with self.subTest(state=state):
                if state == 'conflict':
                    session(self.home, self.home, self.env, 'coordinator')
                if state == 'unknown':
                    self.env['SELF'] = 'fail'
                for command in LISTED:
                    self.check(command, True, UNKNOWN if state == 'unknown' else REFUSAL)
                self.check('docket note demo-1 "launch.py start"')
                self.check('hc send loop "docket close demo-1"')

    def test_unrestricted(self):
        for role in ('coordinator', None):
            session(self.home, self.repo, self.env, role)
            for command in LISTED:
                self.check(command)

    def test_coexisting_coordinators(self):
        for own, peer in (({}, dict(scope='A')), (dict(scope='A'), {})):
            pair(self.home, self.repo, self.env, own, peer)
            for command in LISTED:
                self.check(command, bool(own) and command == 'gh pr merge 1', SCOPED)

    def test_reads_and_data_need_no_herdr(self):
        for command in ('docket new example', 'docket note demo-1 "hc run true"',
                        'docket question new --ask "gh pr edit?"', 'docket show demo-1',
                        'docket update demo-1 --title "docket hold"', 'gh pr view 1', 'gh pr merge --help', 'git status',
                        'hc get build', 'hc ls', 'python3 /tmp/closeout.py approved',
                        'echo "launch.py prepare"', 'docket step ls', 'docket hold --help',
                        'launch.py go --help', 'COORDINATOR_HARNESS=codex launch.py restart -h',
                        'docket note demo-1 "launch.py go demo-1"',
                        'docket note demo-1 "COORDINATOR_HARNESS=codex launch.py restart demo-1"',
                        'docket note demo-1 "git push origin feat/x:feat/x"',
                        'docket note demo-1 "gh pr merge 2"',
                        'docket step new demo-1', 'gh pr checkout 1', 'hc interrupt build'):
            self.check(command)
        self.assertFalse(self.calls.exists())

    def test_targets_and_wrappers(self):
        for command in ('hc send missing hi', 'hc keys "$target" enter', 'hc kill missing',
                        'hc rm missing', 'env bash -lc "docket update demo-1 --status=closed"',
                        'true && gh -R org/project pr edit 2', 'echo $(hc run true)',
                        'python3 "$dir/launch.py" prepare', 'command docket --json close demo-1',
                        'uv run python3 ./launch.py prepare', 'uv run ./closeout.py retire',
                        'git -C . push origin feat/demo-1:feat/demo-1'):
            self.check(command, True)
        for command in ('hc send --if idle loop hello', 'hc keys loop enter', 'hc kill loop', 'hc rm loop'):
            self.check(command)

    def test_existing_checks_still_apply(self):
        (self.home / '.config/docket/require-merge-approval').touch()
        (self.home / 'gh').write_text('#!/bin/sh\nexit 1\n')
        (self.home / 'gh').chmod(0o755)
        for role in ('coordinator', 'owner-chat', None):
            session(self.home, self.repo, self.env, role)
            for command in ('docket go demo-1 --owner', 'rm x', 'git push origin main:main', 'gh pr merge 1'):
                payload = dict(cwd=str(self.repo), tool_input=dict(command=command))
                result = subprocess.run([HOOK], cwd=self.repo, env=self.env, text=True,
                                        capture_output=True, input=json.dumps(payload))
                self.assertEqual(result.returncode, 2, result.stderr)

    def test_fast_paths(self):
        del self.env['HC_TERMINAL_ID']
        self.check('hc send build hi')
        self.assertFalse(self.calls.exists())
        session(self.home, self.repo, self.env, ticket='demo-1')
        self.check('hc send loop hi')
        self.assertEqual(self.calls.read_text().splitlines(), ['get test --json'])
