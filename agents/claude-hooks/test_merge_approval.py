"""Exercise the shell hook with inert command strings and an isolated approval store."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

from test_docket_owner import stub_paths
from test_roles import REFUSAL, SCOPED, UNKNOWN, pair, session

HOOK = Path(__file__).resolve().with_name('block-dangerous-shell.sh')
URL = 'https://github.com/example/project/pull/42'
HEAD = 'a' * 40
MOVED = 'b' * 40
APPROVED = dict(version=1, pull=URL, head=HEAD, approved=True, reason='owner_approved')
PIN = f'--match-head-commit {HEAD}'
MERGE = 'gh pr merge 42 --merge --repo example/project'


@unittest.skipUnless(shutil.which('shfmt'), 'shell guard tests require shfmt')
class MergeApproval(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.home = Path(tmp.name).resolve()
        # Commit hooks export GIT_DIR. Never pass it to scratch Git, even for init.
        self.env = {
            'HOME': str(self.home), 'PATH': f'{self.home}:{os.environ["PATH"]}',
            'XDG_CONFIG_HOME': str(self.home / 'xdg'), 'XDG_RUNTIME_DIR': str(self.home),
            # Keep the installed shfmt available to shims under the scratch HOME.
            'MISE_DATA_DIR': os.getenv('MISE_DATA_DIR', str(Path.home() / '.local/share/mise')),
            'ASDF_DATA_DIR': os.getenv('ASDF_DATA_DIR', str(Path.home() / '.asdf')),
        }
        self.switch = self.home / '.config/docket/require-merge-approval'
        self.switch.parent.mkdir(parents=True)
        self.switch.touch()
        docket = self.home / 'docket'
        stub_paths(self.home, self.env)
        docket.rename(self.home / 'paths')
        docket.write_text('''#!/bin/sh
echo "docket $*" >> "$HOME/lookups"
[ -z "$GIT_TEST_SENTINEL" ] || exit 1
if [ "$*" = 'guard paths --json' ]; then exec "$HOME/paths" "$@"; fi
if [ "$*" = "pull checkout $PR_URL --json" ]; then
    echo "$CHECKOUT"
    case "$LOOKUP" in
        slow) exec sleep 10 ;;
        old) exit 2 ;;
    esac
    exit 0
fi
[ "$#" = 4 ] && [ "$*" = "pull show $PR_URL --json" ] || exit 1
cat pull.json || exit 1
case "$MODE" in
    timeout) exec sleep 10 ;;
    fail) exit 1 ;;
    error) echo unavailable >&2; exit 1 ;;
esac
''')
        docket.chmod(0o755)
        gh = self.home / 'gh'
        self.env['PR_URL'] = URL
        gh.write_text('''#!/bin/sh
echo "gh $*" >> "$HOME/lookups"
case "$*" in
  "repo view --json url") echo '{"url":"https://github.com/example/local"}' ;;
  "pr view $PR_URL --json baseRefName") echo '{"baseRefName":"'"$BASE"'"}' ;;
  *) exit 1 ;;
esac
''')
        gh.chmod(0o755)
        self.local = self.checkout('local', 'https://github.com/example/local.git')
        self.project = self.checkout('project', 'git@github.com:example/project.git')
        self.output = self.project / 'pull.json'
        self.config = self.home / 'xdg/docket/config.toml'
        self.config.parent.mkdir(parents=True)
        self.configure(self.local, self.project)
        self.env['CHECKOUT'] = json.dumps(dict(reason='tracked', checkout=str(self.project)))

    def checkout(self, name, remote):
        path = self.home / name
        path.mkdir()
        subprocess.run(['git', '-C', path, 'init', '-q'], env=self.env, check=True)
        subprocess.run(['git', '-C', path, 'remote', 'add', 'origin', remote], env=self.env, check=True)
        (path / 'pull.json').write_text(json.dumps(dict(APPROVED, approved=False, reason='missing')))
        return path

    def configure(self, *paths):
        self.config.write_text('repos = ' + json.dumps(list(map(str, paths))))

    def approve(self, path, url=URL):
        (path / 'pull.json').write_text(json.dumps(dict(APPROVED, pull=url)))

    def check(self, command, code, reason=''):
        result = subprocess.run([HOOK], cwd=self.local, text=True, capture_output=True,
                                env=self.env,
                                input=json.dumps({'cwd': str(self.local), 'tool_input': {'command': command}}))
        self.assertEqual(result.returncode, code, result.stderr)
        self.assertNotIn('docket question', result.stderr)
        self.assertIn(reason, result.stderr)
        if reason in (SCOPED, REFUSAL, UNKNOWN):
            self.assertEqual(result.stderr, f'BLOCKED: {reason}\nCommand: {command}\n')
        elif code == 2:
            self.assertIn('gh pr view <number> --repo <owner/name> --json headRefOid', result.stderr)
            self.assertIn('--match-head-commit <sha>', result.stderr)
            self.assertIn("Only the owner can approve this PR by selecting Approve on docket's Pull requests screen. "
                          "Do not ask for approval.", result.stderr)

    def test_scoped_merge_precedes_lookup(self):
        self.approve(self.project)
        pair(self.home, self.local, self.env, dict(scope='A'), {})
        commands = (f'{MERGE} {PIN}', f'gh pr merge 42 {PIN}', f'gh pr merge {URL} {PIN}',
                    f'gh --repo example/project pr merge 42 {PIN}', f'bash -c "{MERGE} {PIN}"',
                    f'true && {MERGE} {PIN}', f'gh pr edit 42 && {MERGE} {PIN}',
                    f'{MERGE} {PIN} --subject --help')
        for command in commands:
            with self.subTest(command=command):
                self.check(command, 2, SCOPED)
        self.assertEqual((self.home / 'calls').read_text().splitlines(),
                         ['get test --json', 'ls --label role=coordinator --json', 'get peer --json'] * len(commands))
        session(self.home, self.local, self.env, 'coordinator', scope='A')
        self.check(f'{MERGE} {PIN}', 2, SCOPED)
        session(self.home, self.local, self.env, 'coordinator', scope='')
        self.check(f'{MERGE} {PIN}', 2, UNKNOWN)
        self.assertFalse((self.home / 'lookups').exists())

    def test_merge_authority(self):
        command = f'{MERGE} {PIN}'
        self.check(command, 2, 'No approval on record')
        session(self.home, self.local, self.env, 'global-coordinator')
        self.check(command, 2, 'No approval on record')
        pair(self.home, self.local, self.env, {}, dict(scope='A'))
        self.check(command, 2, 'No approval on record')
        self.approve(self.project)
        self.check(command, 0)
        session(self.home, self.local, self.env, 'global-coordinator')
        self.check(command, 0)
        self.env['SELF'] = 'fail'
        self.check(command, 2, UNKNOWN)
        del self.env['HC_TERMINAL_ID']
        self.check(command, 0)

    def test_optional_approved_at(self):
        for fields in ({}, dict(approved_at=None), dict(approved_at='2026-12-17T02:23:59.742972041Z'),
                       dict(approved_at='2026-12-17T02:23:59+00:00'), dict(approved_at='2026-12-16t21:23:59-05:00')):
            with self.subTest(fields=fields):
                record = dict(APPROVED, **fields)
                self.output.write_text(json.dumps(record))
                self.check(f'{MERGE} {PIN}', 0)
                self.output.write_text(json.dumps(dict(record, approved=False, reason='missing')))
                self.check(f'{MERGE} {PIN}', 2, 'No approval on record')
                self.output.write_text(json.dumps(dict(record, head=MOVED)))
                self.check(f'{MERGE} {PIN}', 2, 'Wrong head pin')

    def test_signed_receipt_verdict(self):
        # docket-vbl: a v2 (signed) receipt yields the same six-key version 1 verdict.
        # Copied from docket's paired_v2_receipt_keeps_exact_six_key_v1_verdict_and_survives_unpair.
        signed = dict(APPROVED, approved_at='2026-12-17T14:32:00Z')
        self.output.write_text(json.dumps(signed))
        self.check(f'{MERGE} {PIN}', 0)
        self.check(f'{MERGE} --match-head-commit {MOVED}', 2, 'Wrong head pin')
        self.output.write_text(json.dumps(dict(signed, head=MOVED)))
        self.check(f'{MERGE} {PIN}', 2, 'Wrong head pin')

    def test_records_only_verdict_is_refused(self):
        # docket-0my: docket allows a tickets-only pull into the work branch without Approve. This guard doesn't.
        records = dict(APPROVED, reason='records_only', approved_at=None)
        for record in (records, {k: v for k, v in records.items() if k != 'approved_at'}):
            with self.subTest(record=record):
                self.output.write_text(json.dumps(record))
                self.check(f'{MERGE} {PIN}', 2, 'No approval on record')
                self.check(f'{MERGE} --match-head-commit {MOVED}', 2, 'No approval on record')
                self.check(f'{MERGE} {PIN} --auto', 2, 'Remove --auto')
        for change, reason in ((dict(approved_at='2026-12-17T14:32:00Z'), 'No approval on record'),
                               (dict(head=MOVED), 'No approval on record'), (dict(approved=False), 'No approval on record'),
                               (dict(reason='records'), 'No approval on record'),
                               (dict(reason='RECORDS_ONLY'), 'No approval on record')):
            with self.subTest(change=change):
                self.output.write_text(json.dumps(dict(records, **change)))
                self.check(f'{MERGE} {PIN}', 2, reason)

    def test_typed_merge_verdict_is_refused(self):
        for reason in ('type_personal', 'type_prototyping'):
            for pin in (PIN, f'--match-head-commit {MOVED}'):
                with self.subTest(reason=reason, pin=pin):
                    self.output.write_text(json.dumps(dict(APPROVED, reason=reason, approved_at=None)))
                    self.check(f'{MERGE} {pin}', 2, 'No approval on record')

    def test_invalid_typed_merge_verdict(self):
        for reason in ('type_personal', 'type_prototyping'):
            record = dict(APPROVED, reason=reason, approved_at=None)
            for change, error in ((dict(approved=False), 'No approval on record'),
                                  (dict(approved_at='2026-12-17T14:32:00Z'), 'No approval on record'),
                                  (dict(approved_head=MOVED), 'Unexpected approval response'),
                                  (dict(blockers=['a-1']), 'Unexpected approval response'),
                                  (dict(reason='type_production'), 'No approval on record')):
                with self.subTest(reason=reason, change=change):
                    self.output.write_text(json.dumps(dict(record, **change)))
                    self.check(f'{MERGE} {PIN}', 2, error)

    def test_approval_carried_verdict_is_refused(self):
        carried = dict(APPROVED, reason='approval_carried', approved_at='2026-12-15T00:00:00Z', approved_head=MOVED)
        for fields in ({}, dict(head=MOVED), dict(approved=False)):
            with self.subTest(fields=fields):
                self.output.write_text(json.dumps(dict(carried, **fields)))
                self.check(f'{MERGE} {PIN}', 2, 'No approval on record')

    def test_approval_carried_requires_valid_approved_head(self):
        carried = dict(APPROVED, reason='approval_carried', approved_at='2026-12-15T00:00:00Z')
        for fields in ({}, dict(approved_head=None), dict(approved_head=True), dict(approved_head='b' * 39),
                       dict(approved_head='g' * 40), dict(approved_head=MOVED.upper())):
            with self.subTest(fields=fields):
                self.output.write_text(json.dumps(dict(carried, **fields)))
                self.check(f'{MERGE} {PIN}', 2, 'Unexpected approval response')

    def test_approved_head_is_exclusive_to_approval_carried(self):
        for reason in ('owner_approved', 'records_only', 'other'):
            with self.subTest(reason=reason):
                self.output.write_text(json.dumps(dict(APPROVED, reason=reason, approved_head=MOVED)))
                self.check(f'{MERGE} {PIN}', 2, 'Unexpected approval response')
        self.output.write_text(json.dumps(dict(APPROVED, reason='other')))
        self.check(f'{MERGE} {PIN}', 2, 'No approval on record')

    def test_blocked_verdict_names_tickets_to_resolve(self):
        self.output.write_text(json.dumps(dict(APPROVED, reason='blocked', approved=False, approved_at=None,
                                               blockers=['a-1', 'b-2'])))
        self.check(f'{MERGE} {PIN}', 2,
                   'Close or resolve the blocking tickets: a-1, b-2. Then retry with a fresh pin.')

    def test_malformed_blocked_verdict_is_unexpected(self):
        blocked = dict(APPROVED, reason='blocked', approved=False, approved_at=None, blockers=['a-1'])
        for change in (dict(approved=True), dict(approved=0), dict(approved_at='2026-12-17T14:32:00Z'),
                       dict(blockers=None), dict(blockers='a-1'), dict(blockers=[]), dict(blockers=['a-1', 7]),
                       dict(blockers=['']), dict(blockers=['a-1\n'])):
            with self.subTest(change=change):
                self.output.write_text(json.dumps(dict(blocked, **change)))
                self.check(f'{MERGE} {PIN}', 2, 'Unexpected approval response')
        for key in ('blockers', 'approved_at'):
            with self.subTest(missing=key):
                self.output.write_text(json.dumps({k: v for k, v in blocked.items() if k != key}))
                self.check(f'{MERGE} {PIN}', 2, 'Unexpected approval response')

    def test_blockers_are_exclusive_to_blocked(self):
        for reason, fields in (('owner_approved', {}), ('records_only', {}),
                               ('approval_carried', dict(approved_head=MOVED)), ('missing', dict(approved=False))):
            with self.subTest(reason=reason):
                self.output.write_text(json.dumps(dict(APPROVED, reason=reason, blockers=['a-1'], **fields)))
                self.check(f'{MERGE} {PIN}', 2, 'Unexpected approval response')

    def test_invalid_approved_at(self):
        for value in (123, True, '', 'yesterday', '2026-12-17', '2026-12-17T02:23:59',
                      '2026-12-17 02:23:59Z', '2026-12-17T02:23Z', '2026-12-17T02:23:59+0000',
                      '2026-02-30T02:23:59Z', '2026-12-17T24:23:59Z', '2026-12-17T02:23:59+00:60'):
            with self.subTest(value=value):
                self.output.write_text(json.dumps(dict(APPROVED, approved_at=value)))
                self.check(f'{MERGE} {PIN}', 2, 'Unexpected approval response')

    def test_invalid_fields(self):
        for change in (dict(approved=False), dict(approved=1), dict(head=MOVED), dict(head=None),
                       dict(head=HEAD.upper()), dict(pull=URL + '1'), dict(reason='other'),
                       dict(version=True), dict(version=1.0), dict(version=2), dict(version='1'),
                       dict(extra=True), dict(approved_at=None, extra=True)):
            with self.subTest(change=change):
                self.output.write_text(json.dumps(dict(APPROVED, **change)))
                self.check(f'{MERGE} {PIN}', 2, URL)

    def test_invalid_output(self):
        valid = json.dumps(APPROVED)
        for value in ('', '[]', 'junk', valid[:-1], valid + ' text', valid + '\n' + valid,
                      '{"approved": false, ' + valid[1:], json.dumps(dict(approved=True, verdict=APPROVED)),
                      json.dumps({k: v for k, v in APPROVED.items() if k != 'head'})):
            with self.subTest(value=value):
                self.output.write_text(value)
                self.check(f'{MERGE} {PIN}', 2, URL)

    def test_failed_read(self):
        self.approve(self.project)
        for mode in ('fail', 'error', 'timeout'):
            with self.subTest(mode=mode):
                self.env['MODE'] = mode
                self.check(f'{MERGE} {PIN}', 2, 'Could not read approval')

    def test_approved_merge_does_not_require_guard_paths(self):
        self.approve(self.project)
        self.env['FAILURE'] = 'old'
        self.check(f'{MERGE} {PIN}', 0)

    def test_missing_docket(self):
        tools = self.home / 'tools'
        tools.mkdir()
        for name in ('bash', 'cat', 'dirname', 'git', 'grep', 'jq', 'python3'):
            # The running interpreter, not whichever python3 is first on PATH.
            (tools / name).symlink_to(sys.executable if name == 'python3' else shutil.which(name))
        parser = tools / 'shfmt'
        parser.write_text('#!/bin/sh\nPATH="$ORIGINAL_PATH" exec shfmt "$@"\n')
        parser.chmod(0o755)
        self.env.update(PATH=str(tools), ORIGINAL_PATH=os.environ['PATH'])
        self.check(f'{MERGE} {PIN}', 2, 'task docket:install')

    def test_pin(self):
        self.approve(self.project)
        for args, reason in (('', 'Require'), ('--match-head-commit abc', 'Require'),
                             (f'{PIN} --match-head-commit={HEAD}', 'Duplicate'),
                             (f'--match-head-commit {MOVED}', 'Wrong head pin'),
                             ('--match-head-commit "$HEAD"', 'literal'),
                             (f'{PIN} --auto', '--auto'), (f'--auto=true {PIN}', '--auto')):
            with self.subTest(args=args):
                self.check(f'{MERGE} {args}', 2, reason)

    def test_cross_repo(self):
        self.approve(self.project)
        for args in ('42 --merge --repo example/project', URL, '-Rexample/project 42'):
            with self.subTest(args=args):
                self.check(f'gh pr merge {args} {PIN}', 0)

    def test_untracked_checkout(self):
        self.approve(self.project)
        for reason in ('watch_only', 'unconfigured', 'ambiguous', 'wrong_pull', 'unavailable'):
            with self.subTest(reason=reason):
                self.env['CHECKOUT'] = json.dumps(dict(reason=reason, checkout=None))
                self.check(f'{MERGE} {PIN}', 2, reason)

    def test_invalid_checkout(self):
        self.approve(self.project)
        valid = self.env['CHECKOUT']
        for value in ('junk', '{}', '{"reason":"watch_only",' + valid[1:],
                      *(json.dumps(dict(json.loads(valid), **change)) for change in (
                          dict(extra=True), dict(reason='watch_only'), dict(reason='unknown'), dict(reason=[]),
                          dict(checkout=None), dict(checkout=True), dict(checkout='../project')))):
            with self.subTest(value=value):
                self.env['CHECKOUT'] = value
                self.check(f'{MERGE} {PIN}', 2, 'task docket:install')

    def test_failed_checkout(self):
        self.approve(self.project)
        for failure in ('old', 'slow'):
            self.env['LOOKUP'] = failure
            self.check(f'{MERGE} {PIN}', 2, 'task docket:install')

    def test_wrong_record(self):
        self.approve(self.local)
        self.check(f'{MERGE} {PIN}', 2, 'No approval on record')

    def test_shared_walk(self):
        self.approve(self.project)
        parser = self.home / 'shfmt'
        self.env['REAL_SHFMT'] = shutil.which('shfmt')
        parser.write_text('#!/bin/sh\necho call >> "$HOME/calls"\nexec "$REAL_SHFMT" "$@"\n')
        parser.chmod(0o755)
        self.check('gh pr list --repo example/project', 0)
        self.check(f'command gh pr merge {URL} {PIN}; echo "rm"', 0)
        self.assertEqual((self.home / 'calls').read_text(), 'call\n')

    def test_multiple_and_nested_commands(self):
        self.approve(self.project)
        self.check(f'gh pr merge {URL} {PIN}; gh pr merge 43 --repo example/project', 2, 'Require')
        self.env['PR_URL'] = URL + '1'
        self.check(f'docket note dot-123 "$(gh pr merge {URL}1 {PIN})"', 2, 'Unexpected approval')

    def test_implicit_repo(self):
        self.env['PR_URL'] = URL.replace('project', 'local')
        self.env['CHECKOUT'] = json.dumps(dict(reason='tracked', checkout=str(self.local)))
        self.approve(self.local, self.env['PR_URL'])
        self.check(f'gh pr merge 42 {PIN}', 0)
        self.env['CHECKOUT'] = json.dumps(dict(reason='watch_only', checkout=None))
        self.check(f'gh pr merge 42 {PIN}', 2, 'watch_only')

    def test_quoted_data(self):
        for cmd in ('docket new title --body', 'docket note dot-123', 'echo'):
            with self.subTest(cmd=cmd):
                self.check(f"{cmd} 'Use gh pr merge 42 --repo example/project here'", 0)
                self.check(f"{cmd} 'Use `gh pr merge 42` here'", 0)

    def test_shell_strings(self):
        self.approve(self.project)
        for cmd in ('sh -c', 'eval', 'env bash -lc', 'watch', 'ssh host', 'parallel'):
            with self.subTest(cmd=cmd):
                self.check(f"{cmd} 'gh pr merge {URL} {PIN}'", 2, 'not inside a shell string')

    def test_unclear_target_or_chain(self):
        for command in ('gh pr merge --merge', 'cd .; gh pr merge 42'):
            with self.subTest(command=command):
                self.check(command, 2, 'In the PR repository, run this command alone: '
                           'gh pr merge <number> --merge --repo <owner/name>')

    def test_joined_words_require_approval(self):
        for spelling in ("gh p'r' merge", "gh pr 'mer'ge", 'gh pr mer\\\nge',
                         'g"h" p\\r m"er"ge', 'g\\\nh pr merge'):
            with self.subTest(spelling=spelling):
                self.check(f'{spelling} {URL} {PIN}', 2, f'No approval on record for {URL}.')

    def test_approved(self):
        self.env['GIT_TEST_SENTINEL'] = 'inherited'
        self.output.write_text(' ' + json.dumps(APPROVED, sort_keys=True) + '\n')
        self.check(f'{MERGE} {PIN}', 0)
        self.check(f"g'h' p'r' mer'ge' {URL} --match-head-commit={HEAD}", 0)

    def test_bad_quotes(self):
        self.check("g'h' p'r' mer'ge' '42", 2, 'gh pr merge')

    def test_unclear_merge(self):
        for command in ('gh pr "$action" 42', 'gh "$group" merge 42',
                        'bash -c "gh p\'r\' merge 42"', 'echo `gh pr merge 42`'):
            with self.subTest(command=command):
                self.check(command, 2, 'gh pr merge')

    def test_everyday_commands_without_approval(self):
        for command in ('gh pr list --repo "$R" --json number',
                        'gh -R "$R" pr view 5', 'gh --repo "$R" pr view 5',
                        'gh --repo="$R" pr checks 5', 'gh --hostname "$HOST" pr list',
                        'B=x; gh pr create --base main --head $B --title t --body-file f.md',
                        'for r in a b; do gh pr list -R o/$r; done',
                        'gh api repos/o/n/pulls/$N', 'gh pr checks "$PR"',
                        'gh run list --limit 3'):
            with self.subTest(command=command):
                self.check(command, 0)

    def test_repo_value_is_not_a_subcommand(self):
        self.check('gh -R "$R" pr merge 42', 2, 'Ambiguous repository')
        self.check('gh -R "$R" pr "$action" 42', 2, 'Use literal subcommands')

    def test_unrelated_command(self):
        self.check(f'gh pr view {URL} --json headRefOid,state', 0)
        self.check('cd .; gh pr view 42 --json mergeStateStatus', 0)

    def test_squash_and_rebase_refused_before_lookup(self):
        # No approval is on file: a refusal must come from the flag, not from the approval check.
        for flag in ('--squash', '--rebase', '-s', '-r', '-sd', '-dr', '-ms', '--squash=false',
                     '--rebase=true', '--squash=true', '--rebase=false'):
            with self.subTest(flag=flag):
                self.check(f'{MERGE} {PIN} {flag}', 2, 'Use --merge')
                self.assertFalse((self.home / 'lookups').exists())

    def test_plain_merge_flags_allowed(self):
        self.approve(self.project)
        for flags in ('--merge', '-m', '-md', '-d', '--delete-branch', '--admin', '--merge=true',
                      '-dm', '--disable-auto=false'):
            with self.subTest(flags=flags):
                self.check(f'gh pr merge 42 --repo example/project {flags} {PIN}', 0)

    def test_disabled(self):
        self.switch.unlink()
        self.check(f'gh pr merge {URL}', 0)


class LinkedMerge(unittest.TestCase):
    """Merges into a checkout that a ticket folder links to, with the approval switch on and off."""
    check = MergeApproval.check
    approve = MergeApproval.approve
    configure = MergeApproval.configure
    checkout = MergeApproval.checkout

    def setUp(self):
        MergeApproval.setUp(self)
        self.env['BASE'] = 'develop'
        tickets = self.home / 'tickets'
        subprocess.run(['git', '-C', str(self.home), 'init', '-q', str(tickets)], env=self.env, check=True)
        (tickets / 'docket.toml').write_text('code_repo = "../project"\nwork_branch = "develop"\n')
        for args in (['add', 'docket.toml'], ['-c', 'user.name=Demo', '-c', 'user.email=demo@example.test',
                                              '-c', 'commit.gpgsign=false', 'commit', '-q', '-m', 'docket']):
            subprocess.run(['git', '-C', str(tickets), *args], env=self.env, check=True, capture_output=True)
        self.configure(self.local, self.project, tickets)

    def without_switch(self):
        self.switch.unlink()

    def check(self, command, code, reason=''):
        # The approval refusal's RUN_ALONE and APPROVAL text is checked in MergeApproval; linked refusals name the base.
        result = subprocess.run([HOOK], cwd=self.local, text=True, capture_output=True, env=self.env,
                                input=json.dumps({'cwd': str(self.local), 'tool_input': {'command': command}}))
        self.assertEqual(result.returncode, code, result.stderr)
        self.assertIn(reason, result.stderr)

    def test_linked_merge_must_target_work_branch(self):
        self.approve(self.project)
        self.env['BASE'] = 'main'
        self.check(f'{MERGE} {PIN}', 2, 'merges only into its work branch')
        self.without_switch()
        self.check(f'{MERGE} {PIN}', 2, 'merges only into its work branch')

    def test_work_branch_merge_still_needs_approval(self):
        self.check(f'{MERGE} {PIN}', 2, 'No approval on record')
        self.approve(self.project)
        self.check(f'{MERGE} {PIN}', 0)

    def test_work_branch_merge_without_switch_skips_approval(self):
        self.without_switch()
        self.check(f'{MERGE} {PIN}', 0)

    def test_unlinked_merge_without_pin_passes_without_switch(self):
        # Some other checkout is linked, so the walker runs. This checkout is not, and needs no pin.
        self.without_switch()
        self.env['CHECKOUT'] = json.dumps(dict(reason='tracked', checkout=str(self.local)))
        self.check(MERGE, 0)

    def test_lookup_failure_refuses_when_linked(self):
        self.without_switch()
        self.env['CHECKOUT'] = json.dumps(dict(reason='unconfigured', checkout=None))
        self.check(f'{MERGE} {PIN}', 2, 'No tracked checkout')

    def test_unlinked_merge_without_switch_makes_no_lookup(self):
        self.without_switch()
        self.configure(self.local, self.project)
        self.check(f'{MERGE} {PIN}', 0)
        lookups = (self.home / 'lookups').read_text().splitlines() if (self.home / 'lookups').exists() else []
        self.assertFalse([line for line in lookups if 'pull checkout' in line or line.startswith('gh ')], lookups)


class CommitHookIsolation(unittest.TestCase):
    def test_scratch_setup_leaves_calling_repository_untouched(self):
        with tempfile.TemporaryDirectory() as directory:
            bare = Path(directory).resolve()
            env = {'PATH': os.environ['PATH'], 'HOME': str(bare)}
            subprocess.run(['git', '-C', bare, 'init', '--bare', '-q'], env=env, check=True)
            before = (bare / 'config').read_bytes()
            caller = {k: v for k, v in os.environ.items() if not k.startswith('GIT_')}
            with patch.dict(os.environ, dict(caller, GIT_DIR=str(bare)), clear=True):
                fixture = MergeApproval()
                self.addCleanup(fixture.doCleanups)
                fixture.setUp()
            self.assertEqual((bare / 'config').read_bytes(), before)
            self.assertTrue((fixture.project / '.git/config').is_file())


if __name__ == '__main__':
    unittest.main()
