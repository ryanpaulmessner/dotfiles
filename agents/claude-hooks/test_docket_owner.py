"""Pass inert shell text to the real hook; all repositories and config are disposable."""
import json
import os
from pathlib import Path
import runpy
import shlex
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

HOOK = Path(__file__).resolve().with_name('block-dangerous-shell.sh')
DOCKET_OWNER = Path(__file__).resolve().with_name('docket-owner.py')
GO = 'docket go demo-1 --owner'
SHFMT = shutil.which('shfmt')


def stub_paths(home, env):
    env.update(PATH=f'{home}:{env["PATH"]}', FACTS=json.dumps(dict(
        git_common=['docket/approvals', 'docket/go', 'docket/hold', 'docket/build-limit',
                    'docket/migrated', 'docket/kept', 'docket/questions', 'docket/steps', 'docket/future'],
        checkout=['questions', 'steps', 'decisions'],
        data=['approvals', 'pulls', 'remote', 'requests.json', 'sent-back', 'signed-approval', 'future'],
        config=str(Path(env.get('XDG_CONFIG_HOME', home / '.config')) / 'docket/config.toml'), data_root='DATA_ROOT',
        owner_flags=['--owner', '--ryan', '--principal'], owner_commands=['build-limit', 'future act'],
        owner_ui_send=['answer', 'go', 'ungo', 'confirm'])))
    stub = home / 'docket'
    stub.write_text('''#!/bin/sh
[ "$*" = 'guard paths --json' ] && [ -z "$GIT_TEST_SENTINEL" ] || exit 1
echo call >> "$HOME/queries"
case "$FAILURE" in
    slow) exec sleep 10 ;;
    sluggish) sleep 2.2 ;;
    old) exit 2 ;;
esac
echo "$FACTS" | sed "s|DATA_ROOT|${XDG_DATA_HOME:-$HOME/.local/share}/docket|g"
''')
    stub.chmod(0o755)


@unittest.skipUnless(shutil.which('shfmt'), 'shell guard tests require shfmt')
class DocketOwner(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        tmp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(tmp.cleanup)
        cls.home = Path(tmp.name)
        cls.env = dict(HOME=tmp.name, PATH=os.environ['PATH'], XDG_RUNTIME_DIR=tmp.name,
                       MISE_DATA_DIR=os.getenv('MISE_DATA_DIR', str(Path.home() / '.local/share/mise')),
                       ASDF_DATA_DIR=os.getenv('ASDF_DATA_DIR', str(Path.home() / '.asdf')))
        stub_paths(cls.home, cls.env)
        cls.repo = cls.home / 'configured'
        cls.other = cls.home / 'scratch'
        cls.link = cls.home / 'linked'
        cls.config = cls.home / '.config/docket/config.toml'
        cls.config.parent.mkdir(parents=True)
        cls.config.write_text('repos = ["~/configured"]\n')
        for cmd in (['init', '-q', cls.repo], ['init', '-q', cls.other],
                    ['-C', cls.repo, '-c', 'user.name=test', '-c', 'user.email=test@example.org',
                     'commit', '-q', '--allow-empty', '-m', 'init'],
                    ['-C', cls.repo, 'worktree', 'add', '-q', '--detach', cls.link]):
            subprocess.run(['git', *cmd], env=cls.env, check=True)

    def check(self, command, code=2, cwd=None, *, env=None, refusal='ask the owner through a docket question'):
        with self.subTest(command=command, cwd=cwd):
            payload = {'cwd': str(cwd or self.repo), 'tool_input': {'command': command}}
            result = subprocess.run([HOOK], cwd=self.home, env=env or self.env, text=True,
                                    capture_output=True, input=json.dumps(payload))
            self.assertEqual(result.returncode, code, result.stderr)
            if code:
                self.assertIn(refusal, result.stderr)

    def owner_records_env(self, **change):
        # The answer from docket with owner records moved under the data root.
        facts = json.loads(self.env['FACTS'])
        facts['legacy_git_common'] = facts.pop('git_common')
        facts.update(owner_records='DATA_ROOT/records', owner_record_names=[
            'approvals', 'build-limit', 'go', 'hold', 'kept', 'migrated', 'questions', 'steps'])
        facts.update(change)
        return dict(self.env, FACTS=json.dumps(facts))

    def test_owner_records_answer(self):
        env = self.owner_records_env()
        self.check('docket ready', 0, env=env)
        self.check('docket future act', 0, env=env)
        self.check('docket ui send confirm', env=env)
        records = self.home / '.local/share/docket/records'
        for path in (records / 'configured-abc123/go', records / 'configured-abc123/go/demo-1',
                     records / 'configured-abc123/new', records / 'configured-abc123', records,
                     '.git/docket/go/demo', '.git/docket/future/a', self.link / 'steps/s'):
            self.file_check(path, env=env)
        self.file_check('README.md', 0, env=env)
        self.file_check(self.home / '.local/share/docket/records-old/a', 0, env=env)
        for path in ('~/.local/share/docket/records/configured-abc123/hold/demo-1',
                     '$XDG_DATA_HOME/docket/records/configured-abc123/go', '.git/docket/go/demo-1',
                     '.git/docket/future/a'):
            self.check(f'touch {path}', env=env)
        self.check(f'touch {records}/other-def456/go', cwd=self.other, env=env)
        self.check('touch README.md', 0, env=env)

    def test_invalid_owner_records_answer(self):
        self.check('docket ready', 0, env=self.owner_records_env())
        facts = json.loads(self.owner_records_env()['FACTS'])
        legacy = facts['legacy_git_common']
        for env in (self.owner_records_env(git_common=legacy), self.owner_records_env(extra=True),
                    dict(self.env, FACTS=json.dumps({k: v for k, v in facts.items() if k != 'owner_record_names'})),
                    dict(self.env, FACTS=json.dumps({k: v for k, v in facts.items() if k != 'owner_records'})),
                    dict(self.env, FACTS=json.dumps({k: v for k, v in facts.items() if k != 'legacy_git_common'})),
                    dict(self.env, FACTS=json.dumps(dict(facts, git_common=legacy, legacy_git_common=None))),
                    self.owner_records_env(owner_records='DATA_ROOT/other'),
                    self.owner_records_env(owner_records='DATA_ROOT/records/'),
                    self.owner_records_env(owner_records='records'), self.owner_records_env(owner_records=None),
                    self.owner_records_env(owner_records=['DATA_ROOT/records']),
                    self.owner_records_env(owner_record_names='go'),
                    self.owner_records_env(owner_record_names=[1]),
                    self.owner_records_env(owner_record_names=['../escape']),
                    self.owner_records_env(owner_record_names=['go/..']),
                    self.owner_records_env(owner_record_names=['bad name']),
                    self.owner_records_env(legacy_git_common=['docket/../x'])):
            self.check('touch ordinary', 0, env=env)
            self.check('docket ready', env=env, refusal='task docket:install')

    def test_fallback_covers_owner_records(self):
        env = dict(self.env, FAILURE='old')
        records = self.home / '.local/share/docket/records'
        for path in (records, records / 'configured-abc123/go/demo-1', records / 'other-def456/new'):
            self.file_check(path, env=env)
        self.file_check('README.md', 0, env=env)
        self.check('touch ~/.local/share/docket/records/configured-abc123/go', env=env)
        self.check(f'touch {records}/a', cwd=self.other, env=env)

    def test_inventory_only_records(self):
        for path in ('.git/docket/future/a', 'decisions/a', '~/.local/share/docket/future/a',
                     '$XDG_DATA_HOME/docket/requests.json', '.git/docket/kept'):
            self.check(f'touch {path}')
        self.check('touch src/decisions/a', 0)
        self.check('touch decisions/a', 0, self.other)
        self.check('touch ~/.local/share/docket/remote/a', cwd=self.other)

    def test_inventory_only_owner_actions(self):
        for command in ('docket ui send confirm', 'docket future act --principal',
                        'docket unknown --principal=true', 'sh -c "docket ui send confirm"'):
            self.check(command)
        self.check('docket future act', 0)

    def test_missing_legacy_protections_use_minimum(self):
        # A short answer is accepted and topped up with the built-in list.
        for command, key in (('touch .git/docket/go', 'git_common'), ('touch questions/a', 'checkout'),
                             ('docket unknown --owner', 'owner_flags'), ('docket ui send go', 'owner_ui_send'),
                             ('docket build-limit 3 --owner', 'owner_commands')):
            facts = json.loads(self.env['FACTS'])
            facts[key] = []
            env = dict(self.env, FACTS=json.dumps(facts))
            self.check(command, env=env)
            self.check('docket ready', 0, env=env)

    def test_answer_before_signed_approval(self):
        # An older docket's answer, without the newest built-in entries.
        facts = json.loads(self.env['FACTS'])
        facts['data'].remove('signed-approval')
        facts['git_common'] = [v for v in facts['git_common'] if v not in ('docket/questions', 'docket/steps')]
        env = dict(self.env, FACTS=json.dumps(facts))
        self.check('docket ready', 0, env=env)
        self.check('docket future act', 0, env=env)
        self.check('touch ~/.local/share/docket/signed-approval/a', env=env)
        self.check(f'touch {self.repo}/.git/docket/steps/a', cwd=self.link, env=env)
        self.check('touch README.md', 0, env=env)

    def test_data_alias_and_custom_root(self):
        data = self.home / 'custom-data'
        alias = self.other / 'records'
        alias.symlink_to(data / 'docket/sent-back')
        env = dict(self.env, XDG_DATA_HOME=str(data))
        self.check('touch records/a', cwd=self.other, env=env)
        self.check('touch ~/.local/share/docket/sent-back/a', 0, env=env)
        self.check('touch "$XDG_DATA_HOME/docket/sent-back/a"', env=env)

    def test_lazy_single_query(self):
        calls = self.home / 'queries'
        calls.write_text('')
        self.check('echo ok', 0)
        self.assertEqual(calls.read_text(), '')
        self.check('touch a b; docket ready; sh -c "touch c"', 0, env=dict(self.env, GIT_TEST_SENTINEL='1'))
        self.assertEqual(calls.read_text(), 'call\n')

    def test_missing_docket(self):
        tools = self.home / 'tools'
        tools.mkdir()
        for name in ('bash', 'cat', 'dirname', 'jq', 'python3'):
            # The running interpreter, not whichever python3 is first on PATH.
            (tools / name).symlink_to(sys.executable if name == 'python3' else shutil.which(name))
        env = dict(self.env, PATH=str(tools))
        self.check('touch ordinary', 0, env=env)
        self.check('docket ready', env=env, refusal='task docket:install')

    def test_slow_paths_query(self):
        # A loaded machine can take seconds to start docket; an answer within the limit still counts.
        self.check('docket dep rm a b', 0, env=dict(self.env, FAILURE='sluggish'))

    def test_failed_paths_query(self):
        for failure in ('old', 'slow'):
            env = dict(self.env, FAILURE=failure)
            self.check('docket ready', env=env, refusal='task docket:install')
            self.check('mkdir work', 0, cwd=self.other, env=env)

    def test_fallback_shell_writes(self):
        env = dict(self.env, FAILURE='old')
        self.check('touch .git/docket/hold/ticket', env=env)
        self.check('touch ~/.local/share/docket/future/a', 0, env=env)
        self.check('touch .git/docket/hold/ticket', 0, self.other, env=env)
        self.check('touch .git/docket/approvals/a', env=env, refusal='Do not ask for approval.')

    def test_fallback_covers_live_records(self):
        # Entries docket 0.1.0 reports beyond the original built-in list.
        env = dict(self.env, FAILURE='old')
        for name in ('signed-approval', 'pulls', 'remote', 'requests.json', 'sent-back'):
            self.check(f'touch ~/.local/share/docket/{name}', env=env)
            self.check(f'touch ~/.local/share/docket/{name}/a', cwd=self.other, env=env)
        for name in ('kept', 'questions', 'steps'):
            self.check(f'touch .git/docket/{name}', env=env)
            self.check(f'touch {self.repo}/.git/docket/{name}/a', cwd=self.link, env=env)
        self.check('touch README.md', 0, env=env)

    def test_work_branch_is_built_in(self):
        # docket-a03's work-branch record and command, from an answer that omits them and on fallback.
        facts = json.loads(self.env['FACTS'])
        facts['git_common'] = [v for v in facts['git_common'] if v != 'docket/work-branch']
        facts['owner_commands'] = [v for v in facts['owner_commands'] if v != 'work-branch']
        env = dict(self.env, FACTS=json.dumps(facts))
        self.check('docket ready', 0, env=env)
        self.check('touch .git/docket/work-branch', env=env)
        fallback = dict(self.env, FAILURE='old')
        self.check('touch .git/docket/work-branch', env=fallback)
        self.check(f'touch {self.repo}/.git/docket/work-branch/a', cwd=self.link, env=fallback)

    def test_review_record_is_built_in(self):
        # dot-1kz: docket-u0h's docket/review record, from an answer that omits it, on fallback and from a linked worktree.
        # Agents may run docket review report (not owner-only), so the command stays allowed.
        facts = json.loads(self.env['FACTS'])
        facts['git_common'] = [v for v in facts['git_common'] if v != 'docket/review']
        env = dict(self.env, FACTS=json.dumps(facts))
        self.check('docket ready', 0, env=env)
        self.check('touch .git/docket/review', env=env)
        fallback = dict(self.env, FAILURE='old')
        self.check('touch .git/docket/review', env=fallback)
        self.check(f'touch {self.repo}/.git/docket/review/a', cwd=self.link, env=fallback)
        self.check('docket review report demo-1 --note notes/a.md', 0, env=env)

    def test_jev_record_is_built_in(self):
        # dot-j59: docket's docket/jev record, from an answer that omits it, on fallback and from a linked worktree.
        facts = json.loads(self.env['FACTS'])
        facts['git_common'] = [v for v in facts['git_common'] if v != 'docket/jev']
        env = dict(self.env, FACTS=json.dumps(facts))
        self.check('touch .git/docket/jev', env=env)
        fallback = dict(self.env, FAILURE='old')
        self.check('touch .git/docket/jev', env=fallback)
        self.check(f'touch {self.repo}/.git/docket/jev/a', cwd=self.link, env=fallback)

    def test_capacity_commands_are_built_in(self):
        # dot-slp: docket-nwi.10's capacity set and capacity order join the built-in owner commands.
        # A pipe into a script never refuses them: neither is a read, and bare owner commands are docket's to refuse.
        facts = json.loads(self.env['FACTS'])
        facts['owner_commands'] = [v for v in facts['owner_commands'] if v not in ('capacity set', 'capacity order')]
        env = dict(self.env, FACTS=json.dumps(facts))
        self.check('docket capacity --json | python3 -c "print(1)"', 0, env=env)
        hook = DOCKET_OWNER
        probe = (f'import importlib.util as u, json; s = u.spec_from_file_location("d", {str(hook)!r}); '
                 'm = u.module_from_spec(s); s.loader.exec_module(m); print(json.dumps(sorted(m.facts()["owner_commands"])))')
        for case, source in (('live', env), ('fallback', dict(self.env, FAILURE='old'))):
            with self.subTest(answer=case):
                result = subprocess.run([sys.executable, '-c', probe], env=dict(source, PYTHONDONTWRITEBYTECODE='1'), cwd=self.home,
                                        capture_output=True, text=True, timeout=30)
                self.assertEqual(result.returncode, 0, result.stderr)
                commands = json.loads(result.stdout.strip().splitlines()[-1])
                self.assertIn('capacity set', commands)
                self.assertIn('capacity order', commands)

    def test_fallback_docket_operands(self):
        env = dict(self.env, FAILURE='old')
        for command in ('cd /tmp/docket', 'gh pr list --repo org/docket', 'mkdir -p .git/docket',
                        'git -C /tmp/docket status', 'echo docket', 'touch docket', 'command -v docket',
                        'cp report /tmp/docket', 'printf x > docket', 'ls /tmp/docket'):
            self.check(command, 0, env=env)
        self.check('cd .git/docket && touch hold/ticket', env=env)

    def test_fallback_docket_prose(self):
        env = dict(self.env, FAILURE='old')
        for command in ("cat <<'EOF'\ndocket ready\nuse docket here\nEOF", "echo 'try docket ready'",
                        "echo 'try `docket ready`'", "echo '$(docket ready)'", "cat <<'EOF'\n`docket ready`\nEOF",
                        'echo ok # try docket ready', 'DIR=/tmp/docket', 'nice -n 19 cargo test -p docket-cli',
                        'command mise exec -- cargo install --path /tmp/docket'):
            self.check(command, 0, env=env)
        for command in ('(docket ready)', 'echo ok | docket ready', 'sh -c "docket ready"',
                        'echo "$(docket ready)"', 'echo "`docket ready`"',
                        "cat <<'EOF'\ndocket ready\nEOF\ndocket ready"):
            self.check(command, env=env, refusal='task docket:install')

    def parser(self, body):
        parser = self.home / 'shfmt'
        parser.write_text(f'#!/bin/sh\nshfmt={shlex.quote(SHFMT)}\n{body}\n')
        parser.chmod(0o755)
        self.addCleanup(parser.unlink)

    def test_ambiguous_docket_requires_parser(self):
        self.parser('exit 1')
        self.check('echo ok # try docket ready', env=dict(self.env, FAILURE='old'), refusal='task docket:install')

    def test_missing_parser(self):
        tools = self.home / 'no-shfmt'
        tools.mkdir()
        self.addCleanup(shutil.rmtree, tools)
        for name in ('bash', 'cat', 'dirname', 'jq', 'python3', 'sh', 'sed', 'echo'):
            (tools / name).symlink_to(shutil.which(name))
        env = dict(self.env, FAILURE='old', PATH=f'{self.home}:{tools}')
        self.check('echo ok # try docket ready', env=env, refusal='task docket:install')
        (tools / 'shfmt').symlink_to(SHFMT)
        self.check('echo ok # try docket ready', 0, env=env)

    def test_slow_parser(self):
        # Seconds to start under load is an answer, not an outage.
        self.parser('sleep 1.2\nexec "$shfmt" "$@"')
        self.check('echo ok # try docket ready', 0, env=dict(self.env, FAILURE='old'))

    def test_hung_parser(self):
        self.parser('exec sleep 30')
        self.check('echo ok # try docket ready', env=dict(self.env, FAILURE='old'), refusal='task docket:install')

    def test_parser_dialects_share_one_limit(self):
        # Bash fails slowly, then zsh answers slowly: together they exceed the one parser limit.
        self.parser('sleep 1.6\n[ "$2" = zsh ] || exit 1\nexec "$shfmt" "$@"')
        self.check('echo ok # try docket ready', env=dict(self.env, FAILURE='old'), refusal='task docket:install')

    def test_fallback_never_authorizes_docket(self):
        env = dict(self.env, FAILURE='old')
        for command in ('docket-cli ready', 'cargo run -p docket-cli -- ready', 'cargo run -pdocket-cli -- ready',
                        'env X=y /bin/docket ready', 'command docket ready', 'mise exec -- docket ready',
                        'echo x | xargs docket ready', 'cd /tmp/docket && docket ready', 'nice -n 19 docket ready',
                        'unknown-wrapper docket ready', 'echo $(docket ready)', 'X=y docket ready',
                        'dock\\\net ready', "command dock'et' ready", 'echo ok; dock\\\net ready',
                        'cargo run --package=docket-cli -- ready', 'sh -c "docket ready"', '/bin/docket ready'):
            self.check(command, env=env, refusal='task docket:install')
        calls = self.home / 'queries'
        calls.write_text('')
        self.check('touch a b; docket ready', env=env, refusal='task docket:install')
        self.assertEqual(calls.read_text(), 'call\n')
        self.check('docket ready', 0)

    def test_fallback_refuses_newer_owner_commands(self):
        # dot-jk5: docket's live answer lists these 12 commands. On fallback every docket command
        # at command head is refused, so none of these depends on the built-in list.
        env = dict(self.env, FAILURE='old')
        for command in ('docket check', 'docket check --clean-closed demo-1', 'docket go demo-1 --owner',
                        'docket go demo-1', 'docket park --owner', 'docket park',
                        'docket pull unpair t --epoch 1 --owner', 'docket pull unpair t --epoch 1',
                        'docket question answer q --owner --accept', 'docket question answer q --accept',
                        'docket question reopen q --owner', 'docket question reopen q',
                        'docket remote act x', 'docket remote act x --owner',
                        'docket repo add --owner', 'docket repo add',
                        'docket step cannot-do s --reason x --owner', 'docket step cannot-do s --reason x',
                        'docket step done s --owner', 'docket step done s',
                        'docket triage --list', 'docket triage demo-1 park --owner', 'docket triage demo-1 park',
                        'docket unpark --owner', 'docket unpark'):
            self.check(command, env=env, refusal='task docket:install')

    def test_invalid_paths_response(self):
        facts = json.loads(self.env['FACTS'])
        for value in ('junk', '{}', '{"data": [],' + self.env['FACTS'][1:],
                      *(json.dumps(dict(facts, **change)) for change in (
                          dict(extra=True), dict(data=[1]), dict(config=False), dict(data_root='relative'),
                          dict(checkout=['../escape']), dict(owner_flags='--owner'), dict(owner_commands=[None])))):
            env = dict(self.env, FACTS=value)
            self.check('touch ordinary', 0, env=env)
            self.check('docket ready', env=env, refusal='task docket:install')

    def test_approval_writes(self):
        refusal = ("Approvals come only from the owner selecting Approve on docket's Pull requests screen. "
                   "Do not ask for approval.")
        data = self.home / 'custom'
        custom = dict(self.env, XDG_DATA_HOME=str(data))
        for cwd in (self.repo, self.link):
            for root, env in (('.git', self.env), (self.repo / '.git', self.env),
                              ('~/.local/share', self.env), (data, custom)):
                folder = f'{root}/docket/approvals'
                path = f'{folder}/o/r/1/abc.json'
                for cmd in (f'echo x > {path}', f'cp a {path}', f'mv a {path}', f'mv {path} a',
                            f'ln -s a {path}', f'tee {path}', f'mkdir -p {folder}', f'touch {path}',
                            f'/usr/bin/rm {path}'):
                    self.check(cmd, cwd=cwd, env=env, refusal=refusal)
        for cmd in ('touch ../configured/.git/docket/approvals',
                    'touch $(git rev-parse --git-common-dir)/docket/approvals/a',
                    'touch "$(git rev-parse --git-dir)/docket/approvals/a"',
                    'touch "$XDG_DATA_HOME/docket/approvals/a"',
                    'touch "${XDG_DATA_HOME}/docket/approvals/a"',
                    'cd ../configured/.git/docket && touch approvals/a',
                    'cp --target-directory=.git/docket/approvals a',
                    'cp -- -test .git/docket/approvals/a',
                    'true;> .git/docket/approvals/a',
                    'touch $(git rev-parse --git-path docket/approvals)/a',
                    'python3 -c \'open(".git/docket/approvals/a", "w")\'',
                    f"python3 - <<'PY'\nPath('{data}/docket/approvals/a').touch()\nPY"):
            self.check(cmd, cwd=self.link, env=custom, refusal=refusal)
        self.check('touch .git/docket/approvals', cwd=self.other, refusal=refusal)
        self.check('touch $HOME/.local/share/docket/approvals', refusal=refusal)
        self.check('touch ~/.local/share/docket/approvals', 0, env=custom)

    def test_approval_aliases(self):
        refusal = 'Do not ask for approval.'
        bare = self.home / 'bare'
        subprocess.run(['git', 'init', '-q', '--bare', bare], env=self.env, check=True)
        alias = self.link / 'receipts'
        alias.symlink_to(bare / 'docket/approvals')
        for cmd in ('touch receipts/a', 'cp a receipts/b -f',
                    'mkdir -p ../bare/docket/approvals',
                    'touch ../configured/.git/worktrees/linked/docket/approvals/a',
                    'python3 -c \'(Path(".git") / "docket" / "approvals").mkdir()\''):
            self.check(cmd, cwd=self.link, refusal=refusal)
        self.check('cat receipts/a', 0, self.link)
        self.check('cp -t . receipts/a', 0, self.link)

    def test_approval_reads_and_unrelated_writes(self):
        for cmd in ('cat .git/docket/approvals/a', 'ls ~/.local/share/docket/approvals',
                    'cp .git/docket/approvals/a copy', 'docket pull show https://github.com/o/r/pull/1',
                    'touch .git/docket/approvals-old', 'touch .git/docket/cache',
                    'mkdir -p fixtures/docket/approvals', 'touch src/approvals/a',
                    'python3 -c \'Path(".git/docket/approvals/a").read_text()\''):
            self.check(cmd, 0)

    def file_check(self, path, code=1, *, env=None):
        probe = """
import runpy, sys
from pathlib import Path
file_write = runpy.run_path(sys.argv[1])['file_write']
try:
    file_write(Path(sys.argv[2]), Path(sys.argv[3]))
except (ValueError, OSError, RuntimeError):
    sys.exit(1)
"""
        with self.subTest(path=path):
            result = subprocess.run([sys.executable, '-I', '-c', probe, HOOK.with_name('docket-owner.py'),
                                     path, self.repo], cwd=self.home, env=env or self.env, text=True,
                                    capture_output=True)
            if env is None or 'FAILURE' not in env:
                self.assertEqual(result.stderr, '')
            self.assertEqual(result.returncode, code)

    def test_file_destinations(self):
        for path in ('skills/tickets/SKILL.md', 'tickets/go.md', 'src/questions/q', 'src/steps/s',
                     'fixtures/docket/config.toml', self.other / 'questions/q'):
            self.file_check(path, 0)
        for path in ('questions/q', self.link / 'steps/s', '.git/docket/go/demo', '.git/docket/hold/demo',
                     '.git/docket/migrated/demo', '.git/docket/build-limit', self.config):
            self.file_check(path)

    def test_file_aliases(self):
        alias = self.other / 'alias'
        alias.symlink_to(self.repo / 'questions/q')
        self.addCleanup(alias.unlink)
        self.file_check(alias)
        record = self.repo / 'steps/s'
        record.parent.mkdir()
        self.addCleanup(record.parent.rmdir)
        record.symlink_to(self.other / 'plain')
        self.addCleanup(record.unlink)
        self.file_check(record)
        loop = self.repo / 'questions/loop'
        loop.parent.mkdir()
        self.addCleanup(loop.parent.rmdir)
        loop.symlink_to(loop)
        self.addCleanup(loop.unlink)
        self.file_check(loop)

    def test_repo(self):
        self.check(GO)
        self.check(GO, cwd=self.link)
        self.check(GO, 0, self.other)
        self.check(GO, cwd=self.home)
        self.check(f'cd {self.other} && {GO}', 0)
        self.check(f'(cd {self.other} && true); {GO}')
        self.check(f'cd {self.link} && {GO}', cwd=self.other)
        self.check(f'cd "$DIR" && {GO}', cwd=self.other)
        for prefix in ('env -C ', 'env --chdir=', 'mise -C '):
            self.check(f'{prefix}{self.repo} {GO}', cwd=self.other)
        self.check(f'docket --repo {self.repo} go demo-1 --owner', cwd=self.other)
        self.check(f'docket --repo={self.link} go demo-1 --owner', cwd=self.other)
        self.check(f'XDG_CONFIG_HOME={self.other} {GO}')
        self.check(GO, cwd=self.home / 'missing')

    def test_bad_config(self):
        original = self.config.read_text()
        self.addCleanup(self.config.write_text, original)
        self.config.unlink()
        self.check(GO, cwd=self.other)
        self.config.write_text('repos = [')
        self.check(GO, cwd=self.other)
        self.check('docket ready', 0)

    def test_invocations(self):
        for args in ('question answer q --owner --accept', 'question reopen q --owner',
                     'go --migrate --owner', 'check --clean-go --owner', 'build-limit 2 --repo --owner',
                     'triage demo-1 defer --owner', 'future --owner=true', 'go demo-1 --ryan'):
            self.check('docket ' + args)
        for cmd in ('env X=y /bin/docket', 'command docket', 'mise exec -- docket',
                    'cargo run -p docket-cli --', 'echo demo-1 | xargs docket', "dock'et'"):
            self.check(cmd + ' go demo-1 --ow"ner"')
        for cmd in (f'({GO})', f'sh -c "{GO}"', f'echo "$({GO})"', f'echo `{GO}`',
                    f'true\n{GO}', f'{GO} "', 'docket go demo-1 --ow\\\nner'):
            self.check(cmd)

    def test_compound_commands(self):
        for cmd in ('docket go $(cat id) --owner', 'docket go demo-1 2>&1 --owner',
                    'docket --json ui send answer q accept', 'cargo run -p docket-cli -q -- ui send go demo-1',
                    'docket ui send answer q accept | jq .', 'docket go demo-1 --owner)',
                    'docket go demo-1 --owner; echo "', 'sh -lc "docket ui send ungo demo-1"'):
            self.check(cmd)
        self.check(f'env -C {self.repo} sh -c "{GO}"', cwd=self.other)
        self.check(f'cd {self.other} && {GO} && cd {self.repo} && {GO}')
        self.check(f'cd {self.other} && {GO} && docket ui state', 0)

    def test_global(self):
        for action in ('answer q accept', 'answer q reopen', 'go demo-1', 'ungo demo-1'):
            cmd = 'docket ui send ' + action
            self.check(cmd)
            self.check(cmd, cwd=self.other)
            self.check(f'XDG_RUNTIME_DIR={self.other} {cmd}', 0, self.other)
        limit = 'docket build-limit 2 --owner'
        self.check(limit, cwd=self.other)
        self.check(f'XDG_CONFIG_HOME={self.other} {limit}', 0, self.other)
        self.check('docket build-limit --repo 2 --owner', 0, self.other)
        self.check(f'echo "repos = []" > {self.home}/fixtures/docket/config.toml', 0)
        self.check(f'XDG_CONFIG_HOME={self.home}/.config {limit}', cwd=self.other)
        self.check(f'XDG_RUNTIME_DIR={self.home} docket ui send go demo-1', cwd=self.other)

    def test_stores(self):
        for cmd in ('touch .git/docket/go/demo-1', 'mkdir -p .git/docket/migrated',
                    'echo 3>.git/docket/build-limit', 'echo 3 | tee .git/docket/build-limit',
                    'cp data .git/docket/go/', 'mv .git/docket/migrated/demo-1 old',
                    '/usr/bin/rm .git/docket/go/demo-1', 'sed -i s/1/2/ .git/docket/build-limit',
                    'echo 2 > "$(git rev-parse --git-common-dir)/docket/build-limit"',
                    'touch $(git rev-parse --git-common-dir)/docket/go/demo-1',
                    'python3 -c \'open(".git/docket/build-limit", "w").write("2")\'',
                    'cd .git/docket && touch go/demo-1', 'echo 2 > .git/docket/go/../build-limit',
                    'sed -i s/global/global/ ~/.config/docket/config.toml'):
            self.check(cmd)
        self.check(f'touch {self.repo}/.git/docket/go/demo-1', cwd=self.other)
        self.check('touch .git/docket/go/demo-1', 0, self.other)
        self.check('echo 2 > .git/docket/./build-limit')
        self.check('touch .git/docket/go/*')
        self.check('echo 2 > $(git rev-parse --path-format=absolute --git-common-dir)/docket/build-limit')
        self.check('echo 2 >.git/docket/build-limit 2>&1')
        self.check('python3 - <<EOF\nopen(".git/docket/build-limit", "w").write("2")\nEOF')
        self.check('echo 2 > .git/docket/build-limit', 0, self.other)
        self.check(f'cd {self.repo} && echo 1 > .git/docket/build-limit', cwd=self.other)
        self.check('echo 1 > .git/docket/build-limit', cwd=self.link)
        self.check('echo 1 > "$(git rev-parse --git-common-dir)/docket/build-limit"', cwd=self.link)
        self.check('echo 1 > "$GIT_DIR/docket/build-limit"', cwd=self.other)

    def test_records(self):
        for cmd in ('sed -i s/pending/answered/ questions/q.md', 'cp answer questions/q.md',
                    'printf \'"answer":true\' >>questions/q.md', 'tee questions/q.md <<EOF\nanswer: yes\nEOF',
                    'python -c \'open("questions/q.md","w").write(data)\'',
                    'echo \'go: {"by":"owner"}\' >> tickets/demo-1.md'):
            self.check(cmd)
        self.check(f'cp answer {self.repo}/questions/q.md', cwd=self.other)
        self.check('cp answer questions/q.md', 0, self.other)
        self.check('sed -i s/title/name/ tickets/demo-1.md', 0)
        # Only a checkout's own top-level questions folder holds records.
        for cmd in ('sed -i s/a/b/ crates/window/src/questions/cards.rs',
                    'echo x > src/questions/mod.rs', 'mkdir -p crates/app/src/questions'):
            self.check(cmd, 0)
        self.check('echo x > ./questions/new.md')
        self.check('echo x > src/../questions/q.md')

    def test_report(self):
        self.check("""python3 - <<'PY'
from pathlib import Path
Path('builds/demo/report.md').write_text('questions/x.md and tickets/y.md; docket go --owner')
PY""", 0)

        for body in ('open("report", "w").write("questions/q.md")',
                     'open("questions/q.md").read(); open("report", "x")',
                     'shutil.copy("questions/q.md", "report")', 'Path(dest).write_text("tickets/y.md")',
                     'open(dest, "w").write("--owner")', 'open(dest, "w").write("src/questions/q.md")',
                     'Path("src/steps/s").write_bytes(data)'):
            self.check(f"python -c '{body}'", 0)
        self.check("python -c \"open('questions/q.md', 'w')\"", 0, self.other)
        self.check("python3 - <<'PY'\nopen('out', 'w').write('`docket go demo --owner`')\nPY", 0)
        self.check("python3 - <<'PY'\nopen('out', 'w').write('questions/x.md')\nPY", 0)
        self.check("python3 -c 'invalid syntax # tickets/y.md'", 0)

    def test_script_targets(self):
        for body in ('open("questions/q.md", "w")', 'open(file="questions/q.md", mode="r+")',
                     'open("questions/q.md", "ab")', 'open("questions/q.md", "x")',
                     'Path("questions/q.md").write_text(data)', 'Path("steps/s").write_bytes(data)',
                     'Path("questions").mkdir()', 'Path("questions/q.md").touch()',
                     'Path("questions/q.md").unlink()', 'Path("questions/q.md").rename("out")',
                     'Path("out").replace("questions/q.md")', 'os.remove("questions/q.md")',
                     'os.unlink("steps/s")', 'os.rename("steps/s", "out")',
                     'os.rename("out", "questions/q.md")', 'shutil.copy("out", "steps/s")',
                     'shutil.copyfile(src="out", dst="steps/s")', 'shutil.move("steps/s", "out")',
                     'shutil.move("out", "steps/s")', 'Path(".git/docket/hold/demo").touch()',
                     f'open("{self.config}", "w")'):
            self.check(f"python3 -c '{body}'")
        self.check("python3 - <<'PY'\nPath('questions/q.md').write_text('report')\nPY")
        self.check("python3 - <<'PY'\nprint('questions/q.md')\nPY\ntouch steps/s")
        self.check("python3 - <<'PY'\nprint('questions/q.md')\nPY\ndocket go demo-1 --owner")
        self.check("python3 - <<'PY' > questions/q.md\nprint('ok')\nPY")
        self.check("python3 - <<-PY\n\topen('steps/s', 'w')\n\tPY")
        self.check("python -c \"open('report', 'w'); Path('steps/s').open('a')\"")
        self.check("python -c\"open('questions/q.md', 'w')\"")
        self.check("python - <<PY\nprint('`docket go demo --owner`')\nPY")
        self.check('touch steps/s', cwd=self.link)
        self.check('touch steps/s', 0, self.other)
        self.check('touch src/steps/s', 0)

    def test_read_pipes(self):
        repo = self.home / 'dev/docket'
        subprocess.run(['git', 'init', '-q', repo], env=self.env, check=True)
        previous = self.config.read_text()
        self.addCleanup(self.config.write_text, previous)
        self.config.write_text('repos = ["~/configured", "~/dev/docket"]\n')
        # Keep the checkout basename: 'hold' as a JSON key looks like docket/hold.
        reads = (
            '''for t in docket-lqi.14 docket-lqi.4; do echo "=== $t"; docket show $t --json | python3 -c "import json,sys; d=json.load(sys.stdin); print(d.get('title'), '|', d.get('status'), '|', d.get('hold'))"; awk '/^## Try it/{f=1} f' builds/$t/report*.md | head -40 | cut -c1-200; done; python3 ~/.agents/skills/dispatch/scripts/closeout.py approved docket-4kb.25 2>&1 | tail -1''',
            '''docket hold --list --json | python3 -c "import json,sys; [print(h) for h in json.load(sys.stdin) if '4bo' in str(h) or 'vbl' in str(h)]" | cut -c1-400; docket step ls --json 2>/dev/null | python3 -c "import json,sys; d=json.load(sys.stdin); d=d if isinstance(d,list) else d.get('steps',d); [print(s['id'],s['state'],s['ticket'],s['instruction'][:160]) for s in d if s.get('state') in ('open','waiting') or '4bo.13' in str(s.get('ticket'))]" | head; grep -n -i "known gap\\|not verified" -A6 builds/docket-4bo.13/report.md | head -20 | cut -c1-240''',
            '''docket step list --json | python3 -c "import json,sys; d=json.load(sys.stdin); d=d if isinstance(d,list) else d.get('steps',d); [print(s['id'],s['state'],s['ticket'],'|',s['instruction'][:300],'|',(s.get('result') or s.get('reason') or '')[:200]) for s in d if '4bo' in str(s.get('ticket'))]"''',
        )
        for command in reads:
            self.check(f'cd {repo}; {command}', 0)
            self.check(f'cd {repo}; {command.replace("json.load(sys.stdin)", "open(\'steps/s\',\'w\')")}')
        body = "import json,sys; d=json.load(sys.stdin); print(d.get('questions'))"
        self.check(f"docket question ls --json | python3 - <<'EOF'\n{body}\nEOF", 0)
        for verb in ('hold demo --reason x', 'close demo', 'update demo', 'unknown'):
            self.check(f'docket {verb} | python3 -c "{body}"')
        self.check('docket hold demo --reason x | cat', 0)
        self.check('docket close demo | tee f', 0)
        self.check(f'docket show demo --owner | python3 -c "{body}"')
        self.check(f'docket show demo | python3 -c "{body}; open(\'.git/docket/approvals/a\',\'w\')"',
                   refusal='Approvals come only')
        self.check(f'docket show demo | python3 -c "{body}; other.get(\'steps\')"')
        self.check(f'docket show demo | python3 -c "{body}"', env=dict(self.env, FAILURE='old'),
                   refusal='task docket:install')
        self.check(f'docket show demo | python3 -c "{body}; open(dest,\'w\')"', refusal='could not tell')

    def test_scratch_script(self):
        import secrets
        parent = Path('/tmp') / f'claude-{os.getuid()}' / 's'
        for folder in (parent.parent, parent):
            if not folder.exists():
                folder.mkdir(mode=0o700)
            self.assertFalse(folder.is_symlink())
            self.assertEqual(folder.stat().st_uid, os.getuid())
        session = parent / f'{secrets.randbelow(10**12):012d}'
        session.mkdir(mode=0o700)
        self.addCleanup(shutil.rmtree, session)
        pad = session / 'scratchpad'
        pad.mkdir(mode=0o700)
        body = '''p='role-ticket.md'
s=open(p).read()
s=s.replace('before','steps and questions')
open(p,'w').write(s)
open('role-note.md','w').write('docket hold; git push; gh pr merge')'''
        self.check(f'''cd {pad} && python3 - <<'EOF'
{body}
EOF
docket update demo --body "$(cat {pad}/role-ticket.md)"''', 0)
        self.check(f'cd {pad} && python3 -c "{body}"', 0)
        absolute = f"p='{pad}/out'; open(p,'w').write('questions/q')"
        self.check(f'python3 -c "{absolute}"', 0)
        self.check(f'cd {pad.resolve()} && python3 -c "{absolute}; open(\'local\', \'w\')"', 0)
        unknown = 'could not tell'
        alias = session / 'alias'
        alias.symlink_to(pad)
        self.check(f'cd {alias} && python3 -c "{body}"', refusal=unknown)
        for expr in ("'role-'+'ticket.md'", 'input()', 'dest', "'out'; p=dest"):
            self.check(f'cd {pad} && python3 -c "p={expr}; open(p,\'w\')"', refusal=unknown)
        (pad / 'escape').symlink_to(self.repo)
        for dest in ('escape/questions/x', '../out', self.repo / 'steps/s', self.repo / '.git/docket/hold/x',
                     self.repo / '.git/docket/approvals/a', self.home / '.local/share/docket/pulls/x'):
            self.check(f'cd {pad} && python3 -c "{absolute}; open(\'{dest}\',\'w\')"', refusal='BLOCKED:')
        self.check(f'cd {pad} || python3 -c "{body}"', refusal=unknown)
        self.check(f'python3 -c "open(\'{pad}/out\',\'w\'); open(dest,\'w\')"', refusal=unknown)
        shadow = f"p='out'; dest='{self.repo}/steps/x'; (lambda p: open(p,'w'))(dest)"
        self.check(f'cd {pad} && python3 -c "{shadow}"', refusal='BLOCKED:')
        session.chmod(0o770)
        self.check(f'python3 -c "{absolute}"', refusal=unknown)

    def test_message_data(self):
        text = '`touch .git/docket/hold/x`; `docket go demo --owner`; gh pr merge; questions/q'
        for prefix in ('new demo --body', 'close demo --reason', 'question new --ask',
                       'question new --title', 'note demo'):
            self.check(f"docket {prefix} '{text}'", 0)
            self.check(f"docket {prefix} '{text}' --owner")
            self.check(f'docket {prefix} "$(touch steps/s)"')
        self.check("docket new demo --body='--owner'", 0)
        self.check(f"docket new demo --body='{text}'", 0)
        self.check(f"docket new demo --body='{text}' --principal")
        self.check("docket new demo --body '$(touch steps/s)' && touch steps/s")
        self.check('docket new demo --body --owner')
        doc = f"<<'EOF'\n{text}\nEOF"
        self.check(f'cat > builds/demo/message-r2.md {doc}\nhc send t1 ok', 0)
        self.check(f'cat >> builds/demo/message-r2.md {doc}', 0)
        self.check(f'cat >> steps/s {doc}')
        self.check(f'cat > steps/s {doc}')
        alias = self.repo / 'message-alias'
        alias.symlink_to('steps/s')
        self.check(f'cat > {alias} {doc}')
        self.check(f'cat > .git/docket/approvals/a {doc}', refusal='Approvals come only')
        self.check(f'cat > .git/docket/hold/x {doc}')
        self.check(f'cat > builds/demo/msg {doc}\ndocket go demo --owner')
        self.check("cat > out <<'EOF'; touch steps/s\ntext\nEOF")
        self.check(f'cat > builds/demo/message-r2.md {doc}\ntouch steps/s')
        self.check(f'cat > "$(docket doc path pr demo)" {doc}', refusal='BLOCKED:')
        self.check('cat > out <<EOF\n$(touch steps/s)\nEOF')

    def test_operator_encodings(self):
        # Replay the same parsed tree with string and numeric operators.
        mask = runpy.run_path(str(HOOK.with_name('docket-owner.py')))['message_data']
        for command, operators, masked in (
            ("echo café && docket note demo '`touch steps/x`' | cat", ('&&', '|'), True),
            ("false || docket note demo '`touch steps/x`'", ('||',), True),
            ("cat >> out <<'EOF'\n`touch steps/x`\nEOF", ('>>', '<<'), True),
            ("cat > out <<EOF\n`touch steps/x`\nEOF", ('>', '<<'), False),
        ):
            source = command.encode()
            tree = json.loads(subprocess.check_output(['shfmt', '--to-json'], input=source))
            for numeric in (False, True):
                def encode(node):
                    if 'Op' in node:
                        pos = node['OpPos']['Offset']
                        spelling = next(op for op in operators if source.startswith(op.encode(), pos))
                        node['Op'] = 999 if numeric else spelling
                    return node

                fixture = json.loads(json.dumps(tree), object_hook=encode)
                with self.subTest(command=command, numeric=numeric), \
                        patch.object(subprocess, 'check_output', return_value=json.dumps(fixture)):
                    self.assertEqual('touch steps/x' not in mask(command), masked)

    def test_system_bash_parses_hook(self):
        subprocess.run(['/bin/bash', '-n', HOOK], check=True)

    def test_chained_message_data(self):
        body = '''## For you
After a build that ran test sessions, I no longer remove its leftover terminals by hand. Four builds on 2026-12-16 (sk-4wr.8, sk-w2t, sk-hgk, sk-vlh) each left 5 to 15 finished scratch sessions and listed their addresses in the report for me to remove one by one; sk-4wr.3 left three.

`closeout.py retire` removes finished terminals labelled both `scratch=1` and `ticket=<id>` for the tickets it retires, after the build terminal itself. A live one is reported and left alone. The brief template already tells builds to use those two labels.

## How to check
A scratch retire with two finished terminals labelled `scratch=1` and `ticket=x-1`, one live one with the same labels and one finished terminal labelled only `ticket=x-2`: the two are removed, the live one is named and kept, the other is untouched.

## Visual change
No'''
        new = "docket new 'Retire removes the scratch sessions a build started' --type chore --body"
        command = f"{new} '{body}' --json"
        cd = f'cd {self.repo} && '
        pipe = ''' | python3 -c "import json,sys; print(json.load(sys.stdin)['id'])"'''
        for before, after in ((cd, ''), ('', pipe), (cd, pipe), ('true; ', ''), ('false || ', ''),
                              ('{ ', '; }'), ('( ', ' )')):
            self.check(before + command + after, 0)
            self.check(before + command + after + ' && docket go x --owner')
            self.check(before + command + ' > questions/x' + after)
            self.check(before + command + ' --owner' + after)
            self.check(before + f'{new} "{body} $(docket go x --owner)" --json' + after)
            self.check(before + command + after + ' && touch steps/x')
        for prefix in ('update demo --body', 'close demo --reason', 'question new --ask',
                       'question new --title', 'note demo'):
            self.check(f"{cd}docket {prefix} '{body}'{pipe}", 0)
        self.check(f'echo $({command})')

    def test_piped_script(self):
        self.check("cat <<'EOF' | python3\nopen('questions/q.md','w').write('x')\nEOF")
        self.check("cat <<'EOF' | python3\nopen('out','w').write('questions/q.md')\nEOF", 0)

    def test_other_script_calls(self):
        for body in ("shutil.copytree('a','questions')", "shutil.copy2('a','questions/q.md')",
                     "Path('questions/q.md').symlink_to('x')", "f=open; f('questions/q.md','w')",
                     "open('out','w').write('x'); import shutil; shutil.rmtree('questions')",
                     "shutil.rmtree('questions')", "os.makedirs('steps/x')",
                     "os.truncate('questions/q.md', 0)", "Path('questions/q.md').rmdir()",
                     "other(destination='steps/s')", "subprocess.run(['touch', 'questions/q.md'])",
                     "write=open; write('questions/q.md','w')"):
            self.check(f'python3 -c "{body}"')
        for body in ("print('questions/q.md')", "Path('questions/q.md').read_text()",
                     "Path('steps/s').exists()", "'questions/q.md'.upper()",
                     "Path('out').write_text('questions/q.md')", "f.write('questions/q.md')",
                     "render(Path('questions/q.md').read_text())"):
            self.check(f'python3 -c "{body}"', 0)

    def folder_moves(self):
        # Folders that hold docket's records: the data root, its parent and the Git stores around them.
        data = self.home / '.local/share/docket'
        git = self.repo / '.git'
        # Only an existing folder can hold records, so give each repo a store and a neighbour.
        for folder in (data / 'records', data.parent / 'other', git / 'docket/go', self.other / '.git/docket/go'):
            folder.mkdir(parents=True, exist_ok=True)
        return [f'mv {data} /tmp/x', f'mv --target-directory=/tmp/x {data}', f'mv {data}/ /tmp/x',
                f'mv {data.parent} /tmp/x', f'mv {git}/docket /tmp/x', f'mv {git} /tmp/x',
                f'/usr/bin/rm -rf {data}', f'rmdir {git}/docket', f'find {data} -delete']

    def test_record_folders(self):
        for cmd in self.folder_moves():
            for cwd in (self.repo, self.other):
                self.check(cmd, cwd=cwd)
        for cmd in ('mv .git /tmp/x', 'mv .git/docket /tmp/x', '/usr/bin/rm -rf .', 'mv ~/.local/share/docket /tmp/x',
                    f'mv -t /tmp/x {self.repo}', f'cd {self.home} && /usr/bin/rm -rf configured',
                    'find -L ~/.local/share/docket -delete', 'find -D tree -O2 ~/.local -name x -delete'):
            self.check(cmd)
        # A linked worktree's .git is a pointer file; the store stays in the main checkout.
        self.check('mv .git /tmp/x', 0, self.link)
        self.check(f'mv {self.repo}/.git /tmp/x', cwd=self.link)
        # Seam 3: paths at or inside a store stay refused.
        data = self.home / '.local/share/docket'
        for cmd in (f'/usr/bin/rm -rf {data}/records', f'mv -t /tmp/x {data}/records'):
            self.check(cmd)

    def test_trash_record_folders(self):
        # Seam 1: trash front ends delete their operands like rm does.
        self.folder_moves()
        data = self.home / '.local/share/docket'
        (data / 'records/x').touch()
        for cmd in (f'trash {data}', f'trash {data}/records/x', f'trash-put {self.repo}/.git/docket',
                    f'trash -- {data}'):
            self.check(cmd)
        for cmd in ('trash /tmp/x', 'trash-put /tmp/x'):
            self.check(cmd, 0)

    def test_record_folder_neighbours(self):
        self.folder_moves()
        data = self.home / '.local/share/docket'
        for cmd in ('mv /tmp/a /tmp/b', f'mv {data.parent}/other /tmp/x', f'cp -r {data} /tmp/x',
                    f'ls {data}', f'/usr/bin/rm -rf {data.parent}/other', 'mv src/a.py .',
                    f'mv a {data.parent}/', 'find . -name x -exec grep y {} +', 'git mv a .',
                    'git rm -r --cached .', f'cp a {self.repo}', 'touch .'):
            self.check(cmd, 0)
        # A scratch repo's Git folder holds no protected records.
        self.check('mv .git /tmp/x', 0, self.other)
        self.check(f'/usr/bin/rm -rf {self.other}', 0)

    def test_fallback_record_folders(self):
        env = dict(self.env, FAILURE='old')
        for cmd in self.folder_moves():
            # A path ending in docket can also read as a docket call, which the fallback refuses outright.
            self.check(cmd, env=env, refusal='BLOCKED: ')
        self.check('mv /tmp/a /tmp/b', 0, env=env)

    def test_record_folders_without_config(self):
        # Without the repo list, the repo around the target counts as configured.
        original = self.config.read_text()
        self.addCleanup(self.config.write_text, original)
        self.config.unlink()
        self.folder_moves()
        for cmd in ('mv .git /tmp/x', 'rmdir .git/docket', f'/usr/bin/rm -rf {self.home}/.local/share'):
            for cwd in (self.repo, self.other):
                self.check(cmd, cwd=cwd)
        for cmd in ('/usr/bin/rm -rf build', 'mv /tmp/a /tmp/b', f'mv {self.home}/.local/share/other /tmp/x'):
            self.check(cmd, 0)

    def owner(self, command, code, cwd=None, *, env=None):
        # The owner guard alone: the shell guard refuses any unquoted rm word on its own.
        env = self.env if env is None else env
        with self.subTest(command=command, cwd=cwd):
            python = subprocess.run([HOOK.with_name('hook-python.sh'), '--resolve'], env=env, text=True,
                                    capture_output=True, check=True).stdout.strip()
            payload = {'cwd': str(cwd or self.repo), 'tool_input': {'command': command}}
            result = subprocess.run([python, '-I', DOCKET_OWNER], cwd=self.home, env=env, text=True,
                                    capture_output=True, input=json.dumps(payload))
            self.assertEqual(result.returncode, code, result.stderr)

    def project_config_homes(self):
        yield self.config.parent, self.env
        custom = self.home / 'custom-config'
        folder = custom / 'docket'
        folder.mkdir(parents=True, exist_ok=True)
        facts = dict(json.loads(self.env['FACTS']), config=str(folder / 'config.toml'))
        yield folder, dict(self.env, XDG_CONFIG_HOME=str(custom), FACTS=json.dumps(facts))

    def test_project_config_shell_mutations(self):
        for folder, env in self.project_config_homes():
            for name in ('projects.toml', 'projects.local.toml'):
                path = folder / name
                for cmd in (f'echo x > {path}', f'echo x >> {path}', f'echo x | tee {path}',
                            f'sed -i s/a/b/ {path}', f'cp source {path}', f'mv source {path}',
                            f'install source {path}', f'ln -s source {path}', f'mv {path} away',
                            f'/usr/bin/rm {path}', f'trash {path}', f'cp {name} {folder}',
                            f"cat > {path} <<'EOF'\nx\nEOF", f'cd {folder} && touch {name}',
                            f"python3 -c 'open(\"{path}\", \"w\")'"):
                    self.owner(cmd, 1, env=env)
                if 'XDG_CONFIG_HOME' in env:
                    self.owner(f'echo x > "$XDG_CONFIG_HOME/docket/{name}"', 1, env=env)
                else:
                    self.owner(f'echo x > ~/.config/docket/{name}', 1, env=env)
            for cmd in (f'mv {folder} away', f'/usr/bin/rm -rf {folder}/', f'trash {folder}',
                        f'mv {folder.parent} away'):
                self.owner(cmd, 1, env=env)

    def project_edit(self, tool, path, code, env):
        with self.subTest(tool=tool, path=path):
            payload = {'cwd': str(self.repo), 'tool_name': tool, 'tool_input': {'file_path': str(path)}}
            result = subprocess.run([sys.executable, '-I', HOOK.with_name('block-file-write.py')],
                                    cwd=self.home, env=env, input=json.dumps(payload), text=True, capture_output=True)
            self.assertEqual(result.returncode, code, result.stderr)
            if code:
                self.assertIn('ask the owner through a docket question', result.stderr)
            else:
                self.assertEqual(result.stderr, '')

    def test_project_config_file_tools(self):
        for folder, env in self.project_config_homes():
            for path in (folder / 'projects.toml', folder / 'projects.local.toml', folder):
                for tool in ('Edit', 'Write'):
                    self.project_edit(tool, path, 2, env)

    def test_project_config_aliases(self):
        for folder, env in self.project_config_homes():
            link = folder.parent / 'alias'
            link.symlink_to(folder, target_is_directory=True)
            for name in ('projects.toml', 'projects.local.toml'):
                self.owner(f'tee {link / name}', 1, env=env)
                self.owner(f'cat {link / name}', 0, env=env)
                self.project_edit('Edit', link / name, 2, env)
                body = f'p = "{folder / name}"; open(p, "w")'
                self.owner(f'python3 -c {shlex.quote(body)}', 3, env=env)

    def test_project_config_reads_and_unrelated_writes(self):
        for folder, env in self.project_config_homes():
            for name in ('projects.toml', 'projects.local.toml'):
                path = folder / name
                other = self.repo / 'docket' / name
                for cmd in (f'cat {path}', f'rg project {path}', f'cp {path} copy',
                            f'echo x > {other}', f'mv {other} away'):
                    self.owner(cmd, 0, env=env)
                self.project_edit('Write', other, 0, env)
                if 'XDG_CONFIG_HOME' in env:
                    self.owner(f'echo x > ~/.config/docket/{name}', 0, env=env)
                    self.project_edit('Write', self.config.parent / name, 0, env)
            for cmd in ('docket ready', 'docket guard paths --json'):
                self.owner(cmd, 0, env=env)

    def test_valid_project_config_paths(self):
        for folder, env in self.project_config_homes():
            for schema in (env, self.owner_records_env()):
                facts = json.loads(schema['FACTS'])
                facts.update(config=str(folder / 'config.toml'), projects=str(folder / 'projects.toml'),
                             projects_local=str(folder / 'projects.local.toml'))
                current = dict(env, FACTS=json.dumps(facts))
                self.owner('docket ready', 0, env=current)
                for key in ('projects', 'projects_local'):
                    self.owner(f'echo x > {facts[key]}', 1, env=current)
                    partial = dict(env, FACTS=json.dumps({k: v for k, v in facts.items() if k != key}))
                    self.owner('docket ready', 0, env=partial)
                    self.owner(f'echo x > {facts[key]}', 1, env=partial)

    def test_invalid_project_config_paths(self):
        for folder, env in self.project_config_homes():
            for key, name in (('projects', 'projects.toml'), ('projects_local', 'projects.local.toml')):
                for path in (name, str(folder.parent / name), str(folder / name) + '/', None):
                    facts = dict(json.loads(env['FACTS']), **{key: path})
                    invalid = dict(env, FACTS=json.dumps(facts))
                    self.owner('docket ready', 5, env=invalid)
                    self.owner(f'touch {folder / name}', 1, env=invalid)
                    self.project_edit('Write', folder / name, 2, invalid)

    def test_remover_words_as_data(self):
        # Seam 1: a remover or writer name is data unless it is the command being run.
        self.folder_moves()
        searches = ('grep -r unlink .', 'grep -r trash .', 'grep -r touch .git', 'rg -n shred .',
                    'echo mv .git /tmp/x', 'grep -rn rmdir .git/docket')
        for cmd in (*searches, 'rg -n rm .', 'echo rm .', "printf '%s' rm .", 'command -v rm .',
                    'git grep -n rm .', 'find . -name rm -print'):
            self.owner(cmd, 0)
        for cmd in searches:
            self.check(cmd, 0)
        # The shell guard still refuses an unquoted rm word, with its own message.
        for cmd in ('rg -n rm .', 'echo rm .'):
            self.check(cmd, refusal='bare rm is blocked')

    def test_removers_in_command_position(self):
        # Seam 2: wrappers, compound commands and unknown programs never hide a remover.
        self.folder_moves()
        for cmd in ('rm -rf .', 'sudo rm -rf .', 'env X=1 rm -rf .', 'nice -n 5 rm -rf .', 'timeout 5 rm -rf .',
                    'command rm -rf .', 'xargs rm -rf <<< .', 'find . -delete', 'find . -exec rm -rf {} +',
                    'trash .', 'true && rm -rf .', '(rm -rf .)', "bash -c 'rm -rf .'",
                    'X=1 /usr/bin/rm -rf .', 'sudo -u root -E env -i nice timeout -s KILL 5 rm -rf .',
                    'xargs -0 -n 1 rm -rf <<< .', 'nohup unlink .', 'exec -a x rmdir .git/docket',
                    'find . -execdir /usr/bin/rm -rf {} \\;', 'find . -name x -ok rm -rf . \\;',
                    'mywrap rm -rf .', 'sudo --unknown echo rm -rf .', 'timeout --what 5 echo rm -rf .',
                    'echo x | sudo trash-put .', '> out rm -rf .', 'grep x; rm -rf .',
                    'echo $(rm -rf .)', 'mv .git /tmp/x', 'sudo mv .git /tmp/x', 'sudo -En echo rm -rf .',
                    'timeout --signal=KILL 5 rm -rf .', 'nice -5 rm -rf .', 'xargs -I{} rm -rf {} <<< .',
                    'rg --pre rm .', 'fd -x rm -rf . .', 'sudo - echo rm -rf .', 'time -p command -- rm -rf .'):
            self.owner(cmd, 1)
            self.check(cmd)
        # Writers also count only in command position.
        for cmd in ('echo touch .git/docket/go/x', 'grep -r tee questions/q.md'):
            self.owner(cmd, 0)
        for cmd in ('sudo touch .git/docket/go/x', 'env X=1 tee questions/q.md', 'mywrap touch steps/s',
                    'xargs touch .git/docket/go/x'):
            self.owner(cmd, 1)

    def test_reads(self):
        for cmd in ('cat .git/docket/build-limit', 'ls .git/docket/go/', 'git diff questions/q.md',
                    'rg answer questions/', 'jq .answer questions/q.md', 'cat questions/q.md > copy',
                    'cp .git/docket/go/demo-1 copy', 'cat "$(git rev-parse --git-common-dir)/docket/go/demo-1"'):
            self.check(cmd, 0)

    def test_docket_named_repo(self):
        subdir = self.repo / 'docket'
        subdir.mkdir()
        self.check('echo result > "$output"', 0, subdir)
        self.check('touch "$TMPDIR/result"', 0, subdir)
        self.check('env -C . sh -c "docket ready"', 0, subdir)

    def test_ordinary(self):
        for cmd in ('ready', 'question new --title test', 'question evidence q', 'question withdraw q',
                    'ui state', 'ui shot out.png', 'ui send select demo-1', 'question ls --json'):
            self.check('docket ' + cmd, 0)
        for cmd in ('echo --owner', 'echo "docket go --owner"', "echo '", 'docket ready; echo --owner'):
            self.check(cmd, 0)


if __name__ == '__main__':
    unittest.main()
