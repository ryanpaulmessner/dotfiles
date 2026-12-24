"""Live role contract with disposable checkouts and a recording hc stand-in."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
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
  'get t686 --json') echo "$KILL_TARGET" ;;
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
INSTRUCTION_REFUSAL = ('Instruction notes come only from owner chat or the repo coordinator. '
                       'Report to the coordinator instead.')
BUILD_REFUSAL = ('Builds do not push, open or merge pull requests, start builds, close out or change ticket status. '
                 'Commit in your worktree and report to the coordinator.')
INSTRUCTION_NOTE = "docket note demo-1 '[instruction abc123def456] resume'"
SCOPED = 'Only the repo coordinator merges. Hand the approved pull request to it with a docket note.'
UNREPORTED = 'This build has not reported yet. Wait for its [<ticket> report] message.'
LISTED = (
    'launch.py prepare', 'python3 /tmp/launch.py fill', 'launch.py start',
    'launch.py round', 'launch.py design', 'launch.py go demo-1', 'launch.py restart demo-1',
    'COORDINATOR_HARNESS=codex python3 /tmp/launch.py go demo-1',
    'COORDINATOR_HARNESS=codex python3 /tmp/launch.py restart demo-1',
    'closeout.py publish', 'closeout.py retire',
    'python3 -B ./closeout.py records', 'closeout.py install', 'closeout.py regate demo-1',
    'hc run --bg true',
    'hc send --wait build hello', 'hc keys build enter', 'hc rm build',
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
            if blocked and refusal == UNREPORTED:
                self.assertTrue(result.stderr.startswith(f'BLOCKED: {refusal} To stop it'), result.stderr)
            elif blocked and refusal:
                self.assertEqual(result.stderr, f'BLOCKED: {refusal}\nCommand: {command}\n')

    def request(self, command="docket new title --owner-request 'text'"):
        self.check(command, True, "Only the owner's chat session can file an owner request. "
                   'File the ticket normally with docket new.')

    def build(self, **labels):
        """A build session in a linked worktree that holds one ticket file."""
        self.other_checkouts()
        self.worktree = self.home / 'linked'
        (self.worktree / 'tickets').mkdir()
        (self.worktree / 'tickets/demo-2.md').touch()
        (self.repo / 'builds/demo-1').mkdir(parents=True)
        session(self.home, self.worktree, self.env, **dict(dict(ticket='demo-1'), **labels))

    def test_build_cannot_publish_or_dispatch(self):
        self.build()
        for command in ('git push -u origin fix/demo-1-x:fix/demo-1-x', 'gh pr create --fill', 'gh pr edit 1',
                        'gh pr merge 1', 'closeout.py publish demo-1', 'python3 /x/launch.py go demo-1',
                        'docket close demo-1 --reason done', 'docket update demo-2 --status closed',
                        'docket hold demo-2 --reason x', 'docket step create x --ticket=demo-1',
                        'bash -c "git push origin fix/demo-1-x:fix/demo-1-x"'):
            self.check(command, True, BUILD_REFUSAL)

    def test_build_can_do_its_own_work(self):
        self.build()
        for command in ('git commit -m "git push later"', 'hc send loop "report"', 'hc run --label scratch=1 true',
                        'hc kill loop', 'docket note demo-1 "close demo-1"', 'docket show demo-1',
                        'docket update demo-1 --title x', 'docket close scratch-1 --reason x',
                        'docket hold scratch-1 --reason x', 'closeout.py approved demo-1', 'gh pr view 1'):
            self.check(command)

    def test_build_rules_leave_other_sessions_alone(self):
        self.build()
        for labels in (dict(ticket='demo-1', scratch='1'), dict(ticket='demo-1', role='issue-chat'), {}):
            session(self.home, self.worktree, self.env, **labels)
            self.check('git push -u origin fix/demo-1-x:fix/demo-1-x')
            self.edit(self.repo / 'README.md')
        session(self.home, self.repo, self.env, 'coordinator')
        self.check('closeout.py publish demo-1')
        self.edit(self.repo / 'README.md')
        del self.env['HC_TERMINAL_ID']
        self.edit(self.repo / 'README.md')

    def edit(self, path, reason=None):
        with self.subTest(path=path):
            payload = dict(cwd=str(self.worktree), tool_name='Write', tool_input=dict(file_path=str(path)))
            result = subprocess.run([sys.executable, '-B', HOOK.with_name('block-file-write.py')], cwd=self.home,
                                    env=self.env, text=True, capture_output=True, input=json.dumps(payload))
            self.assertEqual(result.returncode, 2 if reason else 0, result.stderr)
            if reason:
                self.assertIn(reason, result.stderr)

    def test_build_edits_stay_out_of_the_main_checkout(self):
        self.build(ticket='demo-1,demo-3')
        (self.worktree / 'to-main').symlink_to(self.repo)
        for path in ('README.md', 'new/file', 'tickets/demo-1.md', 'builds/demo-9/report.md', 'builds/demo-1/../x'):
            self.edit(self.repo / path, 'Builds edit only their own worktree')
        self.edit(self.worktree / 'to-main/README.md', 'Builds edit only their own worktree')
        for path in (self.repo / 'builds/demo-1/report.md', self.repo / 'builds/demo-3/evidence/a.png',
                     self.worktree / 'README.md', self.home / 'other/README.md', self.home / 'notes.md'):
            self.edit(path)

    def test_build_edits_stay_out_of_a_separate_ticket_repo(self):
        self.build()
        (self.home / 'other/builds/demo-1').mkdir(parents=True)
        self.edit(self.home / 'other/README.md', 'Builds edit only their own worktree')
        self.edit(self.home / 'other/builds/demo-1/report.md')

    def test_edit_needs_identity_only_in_a_main_checkout(self):
        self.build()
        self.env['SELF'] = 'fail'
        self.edit(self.repo / 'README.md', 'retry the edit')
        self.edit(self.worktree / 'README.md')
        self.edit(self.home / 'notes.md')

    def test_build_cannot_write_instruction_note(self):
        session(self.home, self.repo, self.env, ticket='demo-1')
        self.check(INSTRUCTION_NOTE, True, INSTRUCTION_REFUSAL)

    def test_build_cannot_replace_body_with_instruction(self):
        session(self.home, self.repo, self.env, ticket='demo-1')
        self.check("docket update demo-1 --body 'Notes: [instruction abc123def456 done] x'",
                   True, INSTRUCTION_REFUSAL)

    def test_build_cannot_record_instruction_outcome(self):
        session(self.home, self.repo, self.env, ticket='demo-1')
        self.check('python3 ~/.claude/skills/dispatch/scripts/instruct.py outcome demo-1 abc seen --evidence x',
                   True, INSTRUCTION_REFUSAL)

    def test_owner_chat_and_repo_coordinator_can_write_instructions(self):
        script = 'python3 "$D/instruct.py"'
        for role, commands in (
                ('owner-chat', (f'{script} new demo-1 --text resume',)),
                ('coordinator', (f'{script} outcome demo-1 abc seen --evidence x', f'{script} stop demo-1 abc'))):
            session(self.home, self.repo, self.env, role)
            for command in (INSTRUCTION_NOTE, "docket update demo-1 --body='[instruction abc done] x'", *commands):
                self.check(command)

    def test_build_can_write_ordinary_notes(self):
        session(self.home, self.repo, self.env, ticket='demo-1')
        self.check("docket note demo-1 'gate passed'")
        self.assertFalse(self.calls.exists())

    def test_instruction_refuses_unknown_identity_with_retry(self):
        self.env['SELF'] = 'fail'
        self.check(INSTRUCTION_NOTE, True, UNKNOWN)

    def test_instruction_refuses_scoped_or_wrong_checkout_coordinator(self):
        session(self.home, self.repo, self.env, 'coordinator', scope='demo-epic')
        self.check(INSTRUCTION_NOTE, True, INSTRUCTION_REFUSAL)
        session(self.home, self.repo, self.env, 'coordinator')
        self.other_checkouts()
        for folder in ('other', 'linked'):
            self.repo = self.home / folder
            self.check(INSTRUCTION_NOTE, True, INSTRUCTION_REFUSAL)

    def test_instruction_refuses_other_herdr_sessions(self):
        for labels in ({}, {'role': 'issue-chat'}, {'role': 'global-coordinator'},
                       {'role': 'owner-chat', 'scratch': '1'}):
            with self.subTest(labels=labels):
                session(self.home, self.repo, self.env, **labels)
                self.check(INSTRUCTION_NOTE, True, INSTRUCTION_REFUSAL)

    def test_instruction_outside_herdr_requires_configured_main_checkout(self):
        del self.env['HC_TERMINAL_ID']
        self.check(INSTRUCTION_NOTE)
        self.other_checkouts()
        self.repo = self.home / 'other'
        self.check(INSTRUCTION_NOTE, True, INSTRUCTION_REFUSAL)
        self.assertFalse(self.calls.exists())

    def test_instruction_write_forms(self):
        session(self.home, self.repo, self.env, ticket='demo-1')
        for command in ("command docket --json note --actor sam -- demo-1 '[instru'ction' abc] resume'",
                        "docket-cli update demo-1 --title 'new title' --body='[instruction abc done] x'",
                        'python3 "$D/instruct.py" new demo-1 --text resume',
                        'python3 "$D/instruct.py" stop demo-1 abc'):
            self.check(command, True, INSTRUCTION_REFUSAL)

    def test_instruction_lookalikes_are_ordinary_data(self):
        self.env['SELF'] = 'fail'  # A lookalike must not consult Herdr.
        for command in ("git commit -m 'docket note demo-1 [instruction abc] resume'",
                        "docket update demo-1 --title '[instruction abc] resume'",
                        "docket note demo-1 'ordinary note' --actor '[instruction abc]'",
                        "docket note demo-1 '[instructions for abc]'",
                        'python3 "$D/instruct.py" pending --json', 'instruct.py stop --help'):
            self.check(command)
        self.assertFalse(self.calls.exists())
        session(self.home, self.repo, self.env, ticket='demo-1')
        self.check("hc send loop '[instruction abc] resume'")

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
                for command in (*LISTED, 'hc kill build'):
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

    def kill_target(self, **labels):
        session(self.home, self.repo, self.env, 'coordinator')
        cwd = self.home / 'build-worktree'
        cwd.mkdir(exist_ok=True)
        ticket = labels.get('ticket', 'docket-mrx').partition(',')[0]
        folder = self.repo / 'builds' / ticket
        folder.mkdir(parents=True, exist_ok=True)
        self.env.update(KILL_TARGET=json.dumps(dict(address='t686', state='live', cwd=str(cwd), labels=labels)),
                        REPORT_PATH=json.dumps(dict(path=str(folder / 'report.md'))), TARGET_CWD=str(cwd),
                        REPORT_TICKET=ticket)
        docket = self.home / 'docket'
        docket.write_text(docket.read_text().replace('\n[ "$*"', '''
if [ "$*" = "doc path report $REPORT_TICKET --json" ]; then
    [ "$PWD" = "$TARGET_CWD" ] || exit 1
    printf '%s\\n' "$REPORT_PATH"
    exit 0
fi
[ "$*"''', 1))
        return folder

    def test_kill_refuses_build_without_report(self):
        folder = self.kill_target(ticket='docket-mrx')
        self.kill_file(folder, 'brief.md', 100)
        self.check('hc kill t686', True, UNREPORTED)
        self.kill_file(folder, 'report.md', 200)
        self.kill_file(folder, 'brief-r2.md', 300)
        self.check('hc kill t686', True, UNREPORTED)
        self.kill_file(folder, 'report-r2.md', 300)
        self.check('hc kill t686', True, UNREPORTED)

    def kill_file(self, folder, name, seconds, text='test record'):
        path = folder / name
        path.write_text(text)
        os.utime(path, (seconds, seconds))

    def test_kill_allows_build_with_current_report(self):
        folder = self.kill_target(ticket='docket-mrx,second-1')
        self.kill_file(folder, 'brief.md', 100)
        self.kill_file(folder, 'report.md', 200)
        self.check('hc kill t686')
        self.kill_file(folder, 'brief-r2.md', 300)
        self.kill_file(folder, 'report-r2.md', 400)
        self.check('hc kill t686')

    def test_kill_allows_terminal_without_ticket(self):
        self.kill_target()
        self.env['REPORT_PATH'] = 'unavailable'
        self.check('hc kill t686')

    def test_kill_allows_recorded_deliberate_stop(self):
        folder = self.kill_target(ticket='docket-mrx')
        self.kill_file(folder, 'brief.md', 100)
        old = dict(kind='event', event='recovery', outcome='abandon', stage='build', foreman='tco',
                   at='1970-01-01T00:00:30Z', reason='Build is stuck', evidence='hc kill t686')
        current = dict(old, at='1970-01-01T00:03:00Z')
        unrelated = dict(current, evidence='hc kill tother')
        no_reason = dict(current, reason=' ')
        other_event = dict(current, event='fallback')
        entries = [old, unrelated, no_reason, other_event]
        self.kill_file(folder, 'loop.md', 200, ''.join('- Stage log: ' + json.dumps(row) + '\n' for row in entries))
        self.check('hc kill t686', True, UNREPORTED)
        entries.append(current)
        self.kill_file(folder, 'loop.md', 200, ''.join('- Stage log: ' + json.dumps(row) + '\n' for row in entries))
        self.check('hc kill t686')
        self.kill_file(folder, 'brief-r2.md', 190)
        self.check('hc kill t686', True, UNREPORTED)

    def test_kill_refusal_prints_the_line_that_allows_it(self):
        folder = self.kill_target(ticket='docket-mrx')
        self.kill_file(folder, 'brief.md', 100)
        payload = dict(cwd=str(self.repo), tool_input=dict(command='hc kill t686'))
        result = subprocess.run([HOOK], cwd=self.repo, env=self.env, text=True, capture_output=True,
                                input=json.dumps(payload))
        self.assertIn(str(folder / 'loop.md'), result.stderr)
        line = next(line for line in result.stderr.splitlines() if line.startswith('- Stage log: '))
        self.kill_file(folder, 'loop.md', 200, line + '\n')
        self.check('hc kill t686', True, UNREPORTED)  # The reason is still blank.
        self.kill_file(folder, 'loop.md', 200, line.replace('"reason": ""', '"reason": "stuck"') + '\n')
        self.check('hc kill t686')

    def test_kill_leaves_issue_chat_alone(self):
        self.kill_target(ticket='docket-mrx', role='issue-chat')
        self.env['REPORT_PATH'] = 'unavailable'
        self.check('hc kill t686')

    def test_kill_allows_ticket_labelled_scratch_terminal_without_report(self):
        folder = self.kill_target(ticket='demo-1', scratch='1')
        self.kill_file(folder, 'brief.md', 100)
        self.check('hc kill t686')

    def test_other_cleanup_does_not_require_report(self):
        self.kill_target(ticket='docket-mrx')
        self.check('hc rm t686')
        self.check('closeout.py retire docket-mrx')
        self.check('hc kill t686 --help')

    def test_kill_refuses_unresolvable_build(self):
        folder = self.kill_target(ticket='docket-mrx')
        folder.rmdir()
        self.check('hc kill t686', True, f'Could not read build folder or current brief for docket-mrx: {folder}.')
        self.env['REPORT_PATH'] = 'unavailable'
        self.check('hc kill t686', True,
                   'Could not resolve the main checkout and build folder for docket-mrx from Herdr terminal t686.')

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
