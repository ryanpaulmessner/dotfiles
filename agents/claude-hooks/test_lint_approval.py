import json
import os
from pathlib import Path
import re
import shlex
import shutil
import subprocess
import sys
import tempfile
import unittest

from test_stand_in import stand_in

HOOK = Path(__file__).resolve().with_name('block-sensitive-commit.sh')
ROOT = '''[workspace.lints.clippy]
unwrap_used = "deny"
all = {level = "warn", priority = -1}
[profile.release]
overflow-checks = true
'''
MEMBER = '[lints]\nworkspace = true\n'
GATE_SCRIPTS = ['scripts/gate.sh', 'scripts/lint_floor.py', 'scripts/guard-text.sh', 'scripts/guard_text.py']


class WorkEmail(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.home = Path(folder.name).resolve()
        self.env = {k: v for k, v in os.environ.items() if not k.startswith(('GIT_', 'XDG_'))}
        self.env.update(HOME=str(self.home), GIT_CONFIG_NOSYSTEM='1')
        for name in ('CONFIG_HOME', 'DATA_HOME', 'CACHE_HOME', 'STATE_HOME', 'RUNTIME_DIR'):
            self.env['XDG_' + name] = str(self.home / name)

        dotfiles = self.home / 'dotfiles'
        hooks = dotfiles / 'agents' / HOOK.parent.name
        hooks.mkdir(parents=True)
        for name in (HOOK.name, 'hook-python.sh', 'lint-approval.py', 'commit_words.py'):
            shutil.copy2(HOOK.with_name(name), hooks)
        self.hook = self.home / 'hooks'
        self.hook.symlink_to(hooks)
        self.config = dotfiles / 'gitconfig'
        self.config.write_text('[user]\nemail = work@example.org\n')
        self.repo = self.home / 'dev/work/project'
        self.repo.mkdir(parents=True)
        self.git('init', '-q')

    def git(self, *args):
        subprocess.run(['git', *args], cwd=self.repo, env=self.env, check=True)

    def check_commit(self, code, command='git commit', cwd=None, reason=None):
        payload = {'cwd': str(cwd or self.repo), 'tool_input': {'command': command}}
        result = subprocess.run([self.hook / HOOK.name], cwd=self.home, env=self.env,
                                input=json.dumps(payload), text=True, capture_output=True)
        self.assertEqual(result.stdout, '')
        self.assertNotIn('@', result.stderr)
        self.assertEqual(result.returncode, code, result.stderr)
        if reason:
            self.assertIn(reason, result.stderr)
        elif code == 2:
            self.assertIn('user.email', result.stderr)
            self.assertIn('dotfiles', result.stderr)
            self.assertIn('gitconfig', result.stderr)

    def test_identity_environment(self):
        self.git('config', 'user.email', 'work@example.org')
        for key in ('GIT_AUTHOR_EMAIL', 'GIT_COMMITTER_EMAIL'):
            for value in ('personal@example.org', ''):
                for prefix in (f'{key}={value}', f'export {key}={value} &&', f'env {key}={value}'):
                    with self.subTest(key=key, value=value, prefix=prefix):
                        self.check_commit(2, f'{prefix} git commit')
                with self.subTest(key=key, value=value, source='inherited'):
                    self.env[key] = value
                    self.check_commit(2)
                self.env.pop(key)
            self.check_commit(0, f'{key}=work@example.org git commit')

    def test_explicit_author(self):
        self.git('config', 'user.email', 'work@example.org')
        for separator in (' ', '='):
            for author in ('Other <personal@example.org>', 'Other <>', 'Other', '$AUTHOR'):
                with self.subTest(separator=separator, author=author):
                    self.check_commit(2, f'git commit --author{separator}"{author}"', reason='owner')
            with self.subTest(separator=separator):
                self.check_commit(0, 'GIT_AUTHOR_EMAIL=other@example.org git commit '
                                     f'--author{separator}"Work <work@example.org>"')
        self.check_commit(0, 'git commit -am "--author=example" -- --author=example')

    def test_reused_author_still_checks_committer(self):
        self.git('config', 'user.email', 'work@example.org')
        for option in ('--amend', '-C HEAD', '-cHEAD', '--reuse-message=HEAD', '--reedit-message HEAD'):
            with self.subTest(option=option):
                self.check_commit(2, f'GIT_COMMITTER_EMAIL=other@example.org git commit {option}')
                self.check_commit(0, f'GIT_AUTHOR_EMAIL=other@example.org git commit {option}')
                self.check_commit(2, f'GIT_AUTHOR_EMAIL=other@example.org git commit {option} --reset-author')
                self.check_commit(2, f'git commit {option} --author="Other <other@example.org>"')

    def test_role_config_precedence(self):
        self.git('config', 'user.email', 'work@example.org')
        self.env['TEST_ADDRESS'] = 'personal@example.org'
        for role in ('author', 'committer'):
            key = role + '.email'
            good = f'-c {key}=work@example.org'
            bad = f'-c {role.title()}.Email=personal@example.org'
            for cmd in (f'git {bad} commit', f'git -c {key}= commit',
                        f'git --config-env={key}=TEST_ADDRESS commit',
                        f'git {good} --config-env {key}=TEST_ADDRESS commit',
                        f'GIT_CONFIG_COUNT=1 GIT_CONFIG_KEY_0={key} GIT_CONFIG_VALUE_0=personal@example.org git commit'):
                with self.subTest(cmd=cmd):
                    self.check_commit(2, cmd)
            self.git('config', key, 'personal@example.org')
            with self.subTest(role=role, source='checkout'):
                self.check_commit(2)
            with self.subTest(role=role, source='checkout before user flag'):
                self.check_commit(2, 'git -c user.email=work@example.org commit')
            self.check_commit(0, f'git {bad} {good} commit')
            self.check_commit(0, f'GIT_{role.upper()}_EMAIL=work@example.org git {bad} commit')
            self.git('config', key, 'work@example.org')
        self.git('config', 'user.email', 'other@example.org')
        self.check_commit(0)

    def test_checkout_include_and_numbered_role_precedence(self):
        self.git('config', 'user.email', 'work@example.org')
        included = self.home / 'identity'
        self.git('config', 'include.path', str(included))
        for role in ('author', 'committer'):
            with self.subTest(role=role):
                included.write_text(f'[{role}]\nemail = personal@example.org\n')
                self.check_commit(2)
                self.env.update(GIT_CONFIG_COUNT='1', GIT_CONFIG_KEY_0=role + '.email',
                                GIT_CONFIG_VALUE_0='work@example.org')
                self.check_commit(0)
                self.check_commit(2, f'git -c {role}.email=personal@example.org commit')
                self.env['GIT_CONFIG_VALUE_0'] = 'personal@example.org'
                self.check_commit(0, f'MAILBOX=work@example.org git --config-env={role}.email=MAILBOX commit')
                self.env.pop('GIT_CONFIG_COUNT')

    def test_alternate_config_roots(self):
        other = self.home / 'other'
        (other / 'git').mkdir(parents=True)
        for key, path in [('HOME', '.gitconfig'), ('XDG_CONFIG_HOME', 'git/config')]:
            normal = Path(self.env[key]) / path
            normal.parent.mkdir(parents=True, exist_ok=True)
            normal.symlink_to(self.config)
            (other / path).write_text('[user]\nemail = personal@example.org\n')
            with self.subTest(key=key):
                self.check_commit(2, f'{key}={other} git commit')
            self.check_commit(0, f'{key}={self.env[key]} git commit')
            normal.unlink()

    def test_missing_work_email(self):
        self.check_commit(2)
        self.git('config', 'user.email', '')
        self.check_commit(2)

    def test_work_requires_dotfiles_email(self):
        (self.home / '.gitconfig').symlink_to(self.config)
        self.check_commit(0)
        self.git('config', 'user.email', 'personal@example.org')
        self.check_commit(2)
        self.git('config', 'user.email', 'work@example.org')
        self.check_commit(0)
        self.config.write_text('[user]\nemail =\n')
        self.check_commit(2)
        self.config.unlink()
        self.check_commit(2)

    def test_linked_worktree_uses_main_checkout(self):
        self.git('-c', 'user.name=Fixture', '-c', 'user.email=work@example.org',
                 'commit', '--allow-empty', '-qm', 'base')
        self.git('config', 'user.email', 'personal@example.org')
        self.git('worktree', 'add', '-q', '--detach', self.home / 'linked')
        for cmd in ('cd linked && git commit', 'git -C linked commit', 'git -C dev/work/project commit'):
            with self.subTest(cmd=cmd):
                self.check_commit(2, cmd, self.home)
        self.git('config', 'extensions.worktreeConfig', 'true')
        self.git('-C', self.home / 'linked', 'config', '--worktree', 'user.email', 'work@example.org')
        self.check_commit(0, cwd=self.home / 'linked')
        self.check_commit(2)

    def test_personal_target_is_exempt(self):
        personal = self.home / 'dev/workshop'
        self.git('init', '-q', personal)
        self.git('-C', personal, 'config', 'user.email', 'personal@example.org')
        self.check_commit(0, 'git -C ../../workshop commit')
        self.check_commit(0, 'cd ../../workshop && git commit')
        self.check_commit(2, 'git -C ../work/project commit', personal)

    def test_last_email_override_applies_to_one_commit(self):
        good = '-c user.email=work@example.org'
        bad = '-c User.Email=personal@example.org'
        self.git('config', 'user.email', 'work@example.org')
        for flags in (bad, f'{good} {bad}', '-c user.email='):
            with self.subTest(flags=flags):
                self.check_commit(2, f'git {flags} commit')
        self.git('config', 'user.email', 'personal@example.org')
        self.check_commit(0, f'git {bad} -C . {good} commit')
        self.check_commit(2, f'git {good} commit && git commit')

    def test_config_env_respects_source_and_order(self):
        self.git('config', 'user.email', 'work@example.org')
        self.env['TEST_ADDRESS'] = 'personal@example.org'
        for separator in ('=', ' '):
            option = f'--config-env{separator}user.email=TEST_ADDRESS'
            with self.subTest(separator=separator):
                self.check_commit(2, f'git {option} commit -m probe')
                self.check_commit(0, f'git {option} -c user.email=work@example.org commit')
                self.check_commit(2, f'git -c user.email=work@example.org {option} commit')
        self.env['TEST_ADDRESS'] = 'work@example.org'
        self.check_commit(2, 'TEST_ADDRESS=personal@example.org git --config-env=user.email=TEST_ADDRESS commit')
        self.check_commit(0, 'git -c user.email=other@example.org --config-env=user.email=TEST_ADDRESS commit')
        del self.env['TEST_ADDRESS']
        self.check_commit(2, 'git --config-env=user.email=TEST_ADDRESS commit')

    def test_counted_config_precedes_command_options(self):
        self.git('config', 'user.email', 'work@example.org')
        settings = dict(GIT_CONFIG_COUNT='1', GIT_CONFIG_KEY_0='user.email',
                        GIT_CONFIG_VALUE_0='personal@example.org')
        assignments = ' '.join(f'{key}={value}' for key, value in settings.items())
        for prefix in (assignments, f'export {assignments} &&', 'env ' + assignments):
            with self.subTest(prefix=prefix):
                self.check_commit(2, f'{prefix} git commit')
        self.env.update(settings)
        self.check_commit(2)
        self.check_commit(0, 'git -c user.email=work@example.org commit')
        self.env.update(GIT_CONFIG_COUNT='2', GIT_CONFIG_KEY_1='User.Email',
                        GIT_CONFIG_VALUE_1='work@example.org')
        self.check_commit(0)
        self.check_commit(2, 'GIT_CONFIG_VALUE_1=other@example.org git commit')
        self.check_commit(2, 'GIT_CONFIG_COUNT=3 git commit')

    def test_matching_email_still_checks_staged_content(self):
        (self.repo / 'example').write_text('api_key = ' + 'x' * 20)
        self.git('add', 'example')
        self.env['TEST_ADDRESS'] = 'work@example.org'
        for cmd in ('git -c user.email=work@example.org commit',
                    'git --config-env user.email=TEST_ADDRESS commit',
                    'TEST_ADDRESS=work@example.org git --config-env=user.email=TEST_ADDRESS commit'):
            with self.subTest(cmd=cmd):
                self.check_commit(2, cmd, reason='obvious secret assignment')
        broken = self.home / 'invalid'
        broken.write_text('[invalid')
        self.env.update(GIT_CONFIG_COUNT='1', GIT_CONFIG_KEY_0='include.path',
                        GIT_CONFIG_VALUE_0=str(broken))
        self.check_commit(2, 'git -c user.email=work@example.org commit')
        self.check_commit(2, 'GIT_AUTHOR_EMAIL=work@example.org GIT_COMMITTER_EMAIL=work@example.org git commit',
                          reason='obvious secret assignment')

    def test_indirect_config_needs_a_known_final_email(self):
        self.git('config', 'user.email', 'work@example.org')
        other = self.home / 'git'
        other.write_text('[user]\nemail = personal@example.org\n')
        self.env['OTHER_FILE'] = str(other)
        for cmd in (f'git -c include.path={other} commit',
                    f'git -c user.email=work@example.org -c Include.Path={other} commit',
                    'git --config-env=include.path=OTHER_FILE commit',
                    f'OTHER_FILE={other} git --config-env=include.path=OTHER_FILE commit',
                    f'git -c "includeIf.gitdir:**/project/.git.path={other}" commit',
                    f'GIT_CONFIG_COUNT=1 GIT_CONFIG_KEY_0=include.path GIT_CONFIG_VALUE_0={other} git commit',
                    f'GIT_CONFIG_GLOBAL={other} git commit',
                    'git -c "$SETTING" commit'):
            with self.subTest(cmd=cmd):
                self.check_commit(2, cmd)
        self.check_commit(2, f'git -c include.path={other} -c user.email=work@example.org commit')
        self.check_commit(0, f'git -c include.path={other} -c author.email=work@example.org '
                             '-c committer.email=work@example.org commit')
        self.env['GIT_CONFIG_PARAMETERS'] = "'user.email'='personal@example.org'"
        self.check_commit(2)

    def test_unrelated_config_and_personal_target(self):
        self.git('config', 'user.email', 'work@example.org')
        self.env.update(GIT_CONFIG_COUNT='1', GIT_CONFIG_KEY_0='color.ui', GIT_CONFIG_VALUE_0='false',
                        TEST_NAME='Fixture')
        self.check_commit(0, 'git -c commit.gpgsign=false --config-env=user.name=TEST_NAME commit')
        personal = self.home / 'personal'
        self.git('init', '-q', personal)
        self.env.update(GIT_CONFIG_KEY_0='user.email', GIT_CONFIG_VALUE_0='personal@example.org')
        self.check_commit(0, 'git -c include.path=other commit', personal)
        self.check_commit(0, 'GIT_COMMITTER_EMAIL=personal@example.org git commit '
                             '--author="Other <other@example.org>"', personal)


class Approval(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.base = Path(folder.name).resolve()
        # Keep the real docket off PATH without losing the test runner's Python.
        (self.base / 'python3').symlink_to(sys.executable)
        self.repo = self.base / 'docket'
        self.repo.mkdir()
        self.env = {k: v for k, v in os.environ.items() if not k.startswith('GIT_')}
        self.env.update(HOME=str(self.base), GIT_CONFIG_NOSYSTEM='1',
                        PATH=f'{self.base}:/usr/bin:/bin')
        self.git('init', '-q')
        self.stage('docket.toml', 'prefix = "docket"')
        self.stage('Cargo.toml', ROOT)
        self.stage('member/Cargo.toml', MEMBER)
        self.stage('clippy.toml', 'x = true')
        self.commit('base')

    def commit(self, message):
        self.git('-c', 'user.name=Fixture', '-c', 'user.email=test@example.org', 'commit', '-qm', message)

    def git(self, *args):
        subprocess.run(['git', *args], cwd=self.repo, env=self.env, check=True)

    def stage(self, name, text):
        file = self.repo / name
        file.parent.mkdir(parents=True, exist_ok=True)
        file.write_text(text)
        self.git('add', '--', name)
        return file

    def hook(self, code, cmd='git commit -m test', cwd=None):
        payload = {'cwd': str(cwd or self.repo), 'tool_input': {'command': cmd}}
        result = subprocess.run([HOOK], env=self.env, input=json.dumps(payload),
                                text=True, capture_output=True, cwd=self.base)
        self.assertEqual(result.returncode, code, (cmd, result.stderr))
        return result.stderr

    def answer(self, fingerprint, **overrides):
        question = dict(id='docket-q-0123456789abcdef', ask=f'Approve {fingerprint}?',
                        kind='confirm', status='answered', answer='accept')
        question.update(overrides)
        stub = self.base / 'docket-bin' / 'docket'
        stub.parent.mkdir(exist_ok=True)
        stub.with_name('docket.py').write_text('''import json, os, sys
assert os.getcwd() == %r
q = %r
if sys.argv[1:] == ['question', 'ls', '--json']:
    print(json.dumps([q]))
else:
    assert sys.argv[1:] == ['question', 'show', q['id'], '--json']
    open('../shown', 'w').close()
    print(json.dumps(q))
''' % (str(self.repo), question))
        stand_in(stub, 'exec python3 "$0.py" "$@"')
        self.env['PATH'] = f'{stub.parent}:{self.base}:/usr/bin:/bin'

    def fingerprint(self):
        message = self.hook(2)
        self.assertIn('docket question new --ticket', message)
        return re.search(r'[a-f0-9]{64}', message)[0]

    def test_question_guidance(self):
        self.stage('clippy.toml', 'x=false')
        self.stage('guard/lints.floor.toml', 'x=true')
        self.stage('src/lib.rs', '')
        self.answer('unrelated')
        message = self.hook(2)
        names = 'clippy.toml, guard/lints.floor.toml'
        self.assertEqual(message.splitlines()[0],
                         f'BLOCKED: This commit changes docket lint configuration: {names}. '
                         'That needs owner approval through a docket question.')
        self.assertNotIn('Cannot verify', message)
        self.assertNotIn('docket-dnc.1', message)
        self.assertIn('plain words', message)
        command = shlex.split(message[message.index('docket question new'):])
        for flag in ('--ticket', '--evidence'):
            self.assertEqual(command[command.index(flag) + 1], 'TICKET')
        ask = command[command.index('--ask') + 1]
        self.assertIn(names, ask)
        self.assertNotIn('src/lib.rs', ask)
        self.assertIn('[What changes and why]', ask.splitlines()[:-1])
        self.assertRegex(ask.splitlines()[-1], r'^Fingerprint: [0-9a-f]{64}$')
        self.stage("guard/owner's check", 'test')
        message = self.hook(2)
        command = shlex.split(message[message.index('docket question new'):])
        self.assertIn("guard/owner's check", command[command.index('--ask') + 1])

    def test_approval(self):
        self.stage('Cargo.toml', ROOT.replace('deny', 'allow'))
        digest = self.fingerprint()
        for change in [dict(answer='decline'), dict(ask='wrong'), dict(status='open'),
                       dict(kind='text'), dict(ask=digest + '0')]:
            with self.subTest(change=change):
                self.answer(digest, **change)
                self.hook(2)
        self.answer(digest)
        self.hook(0)
        self.assertTrue((self.base / 'shown').exists())
        self.stage('Cargo.toml', ROOT.replace('deny', 'allow') + '[dependencies]\nx="1"')
        self.hook(0)
        self.stage('Cargo.toml', ROOT.replace('deny', 'warn'))
        self.assertNotEqual(digest, self.fingerprint())

    def test_question_must_still_be_accepted(self):
        self.stage('clippy.toml', 'x=false')
        digest = self.fingerprint()
        self.answer(digest)
        stub = self.base / 'docket-bin/docket'
        answer = stub.with_name('docket.py')
        answer.write_text(answer.read_text().replace('print(json.dumps(q))',
                                                    'print(json.dumps(dict(q, status="open")))'))
        self.hook(2)
        stand_in(stub, 'echo invalid')
        self.assertIn('Cannot verify docket lint approval', self.hook(2).splitlines()[0])
        stand_in(stub, 'exit 1')
        self.hook(2)

    def test_bootstrap(self):
        self.repo = self.base / 'empty' / 'docket'
        self.repo.mkdir(parents=True)
        self.git('init', '-q')
        self.stage('Cargo.toml', ROOT)
        self.env['DOCKET_APPROVED'] = 'yes'
        self.stage('approved', 'accept')
        self.hook(2, 'git commit -m approved')
        self.answer(self.fingerprint())
        self.hook(0)

    def test_unresolved_commit_directory(self):
        self.env.pop('D', None)
        message = self.hook(2, 'D=$(mktemp -d); git -C $D/atlas commit')
        self.assertIn("commit's target directory could not be determined from the command", message)
        self.assertIn('separate command with a literal path', message)
        self.assertNotIn('Errno', message)

    def test_targets(self):
        self.stage('clippy.toml', 'x=false')
        for cmd in ['cd docket && git commit', 'git -C docket commit --amend',
                    'git -Cdocket commit', 'git --git-dir=docket/.git commit',
                    'git --git-dir docket/.git --work-tree docket commit',
                    'GIT_DIR=docket/.git git commit', 'git -C docket/member commit',
                    'echo hi\ngit -C docket commit']:
            with self.subTest(cmd=cmd):
                self.assertIn('question new', self.hook(2, cmd, self.base))
        self.hook(0, 'git -C .. status')
        self.git('worktree', 'add', '-q', '--detach', '../linked')
        self.hook(0, cwd=self.base / 'linked')
        self.git('-C', '../linked', 'update-index', '--chmod=+x', 'clippy.toml')
        self.answer(self.fingerprint())
        self.hook(2, cwd=self.base / 'linked')
        self.answer(re.search('[a-f0-9]{64}', self.hook(2, cwd=self.base / 'linked'))[0])
        self.hook(0, cwd=self.base / 'linked')

    def test_chained_commits(self):
        for name in 'abc':
            (self.repo / name).touch()
        cmd = 'git add a && git commit -m one && git add b && git commit -m two'
        self.hook(0, cmd)
        self.hook(0, cmd + ' && git add c && git commit -m three')
        for other in ['restore a', 'checkout main', 'apply changes', 'stash', 'mv a c',
                      'rm a', 'reset', 'add -p', 'add --edit', 'add --chmod=+x a',
                      'commit -i', '-c x.y=z commit']:
            with self.subTest(other=other):
                self.hook(2, f'{cmd} && git {other} && git commit -m three')

    def test_chained_commit_checks_each_checkout(self):
        self.git('worktree', 'add', '-q', '--detach', '../linked')
        cmd = 'git commit && git -C ../linked commit'
        self.hook(0, cmd)
        self.git('-C', '../linked', 'update-index', '--chmod=+x', 'clippy.toml')
        self.assertIn('Run one commit per command', self.hook(2, cmd))

    def test_chained_commit_refusal(self):
        cmd = 'git add a && git commit -m one && git add b && git commit -m two'
        reason = ('BLOCKED: This command has more than one commit and docket lint configuration differs. '
                  'Run one commit per command.')
        (self.repo / 'clippy.toml').write_text('x=false')
        self.assertEqual(self.hook(2, cmd).splitlines()[0], reason)
        self.git('restore', 'clippy.toml')
        self.stage('member/Cargo.toml', MEMBER + '[dependencies]\nx="1"')
        self.hook(0)
        self.assertEqual(self.hook(2, cmd).splitlines()[0], reason)
        self.git('restore', '--staged', '--worktree', 'member/Cargo.toml')
        (self.repo / 'deny.toml').touch()
        self.assertEqual(self.hook(2, 'git commit && git commit').splitlines()[0], reason)
        self.stage('Cargo.toml', 'bad =')
        self.assertIn('Cannot verify', self.hook(2, cmd).splitlines()[0])

    def test_combined_source_commit(self):
        self.stage('lib.rs', 'pub fn sample() {}').write_text('')
        self.git('config', 'core.autocrlf', 'input')
        for cmd in ['git add . && git commit -m test', 'git commit -am test',
                    'git commit --all', 'git commit -- lib.rs', 'git commit lib.rs']:
            with self.subTest(cmd=cmd):
                self.hook(0, cmd)
        for mode in ['-p', '-i', '--interactive', '--patch']:
            self.hook(2, 'git commit ' + mode)
        self.stage('clippy.toml', 'x=false')
        self.hook(2, 'git commit -am test')
        self.answer(self.fingerprint())
        self.hook(0, 'git add . && git commit -m test')

    def test_commit_all_does_not_write_index(self):
        self.stage('source.txt', 'before')
        unchanged = self.stage('unchanged.txt', 'same content')
        self.commit('tracked files')
        (self.repo / 'source.txt').write_text('after')
        # Stale stat data gives Git something to refresh without changing the diff.
        os.utime(unchanged, (1, 1))
        self.git('config', 'diff.autoRefreshIndex', 'true')
        trace = self.base / 'trace.jsonl'
        self.env['GIT_TRACE2_EVENT'] = str(trace)

        self.hook(0, 'git commit -a -m x')

        events = [json.loads(line) for line in trace.read_text().splitlines()]
        self.assertTrue(any(event.get('event') == 'cmd_name' and event.get('name') == 'diff'
                            for event in events))
        writes = [event for event in events if event.get('event') == 'region_enter'
                  and event.get('category') == 'index' and event.get('label') == 'do_write_index']
        self.assertEqual(writes, [])

    def test_commit_all_blocks_unstaged_sensitive_content(self):
        source = self.stage('source.txt', 'before')
        self.commit('tracked file')
        for text, reason in [
            ('-----BEGIN OPENSSH ' 'PRIVATE KEY' '-----\n', 'private key material'),
            ('~/' '.ssh/fixture-identity\n', 'a local SSH secret path'),
        ]:
            with self.subTest(reason=reason):
                source.write_text(text)
                self.assertIn(reason, self.hook(2, 'git commit --all -m x'))

    def test_plain_commit_blocks_staged_sensitive_content(self):
        source = self.stage('source.txt', '~/' '.ssh/fixture-identity\n')
        source.write_text('clean working copy')
        self.assertIn('a local SSH secret path', self.hook(2))

    def use_shfmt(self):
        # Shims need the real home to find the pinned version.
        real = shutil.which('shfmt')
        stand_in(self.base / 'shfmt', f"HOME={shlex.quote(os.environ['HOME'])} exec {shlex.quote(real)} \"$@\"")

    def test_heredoc_text_is_not_a_command(self):
        self.use_shfmt()
        self.stage('clippy.toml', 'x=false')  # Any commit the check sees here is refused.
        for text in ["git commit isn't run here", 'git commit is not run here', 'say "git commit',
                     'cd /missing\ngit commit', 'git commit $HOME']:
            for cmd in [f"cat > n.md <<'EOF'\n{text}\nEOF", f"cat <<-'EOF' >> n.md\n\t{text}\n\tEOF\necho done",
                        f"cat <<'A' > a; cat <<'B' > b\n{text}\nA\n{text}\nB",
                        f"docket note x --body \"$(cat <<'EOF'\n{text}\nEOF\n)\""]:
                with self.subTest(cmd=cmd):
                    self.hook(0, cmd)
        self.hook(0, "# don't git commit yet\necho ok")

    def test_commits_around_heredocs_are_checked(self):
        self.use_shfmt()
        self.stage('clippy.toml', 'x=false')
        note = "cat > n.md <<'EOF'\nit isn't git commit\nEOF"
        for cmd in [f'{note}\ngit commit -m x', f'git commit -m x\n{note}',
                    "cat > n.md <<'EOF' && git commit -m x\nit isn't\nEOF",
                    "git commit -F - <<'EOF'\nit isn't\nEOF",
                    "git commit -m \"$(cat <<'EOF'\nsay \"it isn't\nEOF\n)\"",
                    'echo a#b && git commit -m x', "echo hi # don't\ngit commit -m x",
                    'git \\\n  commit -m x', 'git commit>log']:
            with self.subTest(cmd=cmd):
                self.assertIn('question new', self.hook(2, cmd))

    def test_heredoc_that_may_run_is_checked(self):
        self.use_shfmt()
        self.stage('clippy.toml', 'x=false')
        body = "<<'EOF'\ngit commit -m x\nEOF"
        for cmd in [f'bash {body}', f'env bash {body}', f'sudo -s {body}', f'unknown {body}', f'"$SHELL" {body}',
                    f'cat {body}'.replace("'EOF'", "'EOF' | bash"), f'cat > x.sh {body}\nbash x.sh',
                    f'cat > x.sh {body}\n./x.sh', f'cat > x.sh {body}\n. ./x.sh', f'source <(cat {body}\n)',
                    'cat <<EOF\n$(\ngit commit -m x\n)\nEOF', f'while read -r x; do $x; done {body}']:
            with self.subTest(cmd=cmd):
                self.assertIn('question new', self.hook(2, cmd))

    def test_unreadable_commands_are_refused(self):
        self.use_shfmt()
        for cmd in ["git commit -m 'open", "bash <<'EOF'\ngit commit -m 'open\nEOF",
                    "cat <<'EOF'\nit isn't\nEOF\ngit commit -m 'open"]:
            with self.subTest(cmd=cmd):
                self.assertIn('Cannot verify', self.hook(2, cmd))

    def test_missing_parser_refuses_heredocs(self):
        if shutil.which('shfmt', path=self.env['PATH']):
            self.skipTest('shfmt is installed in a system directory')
        self.stage('clippy.toml', 'x=false')
        self.assertIn('shfmt', self.hook(2, "cat > n.md <<'EOF'\nit isn't git commit\nEOF"))
        self.assertIn('question new', self.hook(2, 'echo ok; git commit -m x'))

    def test_secret_scan_reads_every_line(self):
        self.use_shfmt()
        self.stage('source.txt', '~/' '.ssh/fixture-identity\n')
        for cmd in ['echo hi\ngit commit -m x', 'cd docket\ngit commit -m x', 'echo a#b && git commit -m x',
                    'echo hi # note\ngit commit -m x', 'git \\\n  commit -m x', 'git commit>log',
                    "cat > n.md <<'EOF'\nit isn't\nEOF\ngit commit -m x"]:
            with self.subTest(cmd=cmd):
                cwd = self.base if cmd.startswith('cd') else None
                self.assertIn('a local SSH secret path', self.hook(2, cmd, cwd))

    def test_ignored_and_raw_bytes(self):
        (self.repo / '.gitignore').write_text('scripts/gate.sh\n')
        (self.repo / 'scripts').mkdir()
        (self.repo / 'scripts/gate.sh').write_text('ignored')
        self.hook(0, 'git add . && git commit')
        self.hook(0, 'git commit -a')
        self.hook(2, 'git add -f . && git commit')
        self.hook(2, 'git add --force . && git commit')
        self.git('config', 'core.autocrlf', 'false')
        self.stage('clippy.toml', 'x=true\r\n')
        self.answer(self.fingerprint())
        self.git('config', 'core.autocrlf', 'input')
        self.hook(2, 'git commit -am test')
        self.hook(0)

    def test_worktree_safety(self):
        cmd = 'git add . && git commit'
        path = self.repo / 'clippy.toml'
        path.chmod(0o755)
        self.hook(2, cmd)
        path.unlink()
        self.hook(2, cmd)
        path.symlink_to('Cargo.toml')
        self.hook(2, cmd)
        path.unlink()
        path.write_text('x = true')
        self.hook(0, cmd)
        (self.repo / 'guard').mkdir()
        untracked = self.repo / 'guard/new'
        untracked.write_text('new')
        self.hook(2, cmd)
        untracked.unlink()
        (self.repo / '.gitattributes').write_text('Cargo.toml filter=example\n')
        self.git('config', 'filter.example.clean', 'touch ran')
        self.hook(2, cmd)
        self.assertFalse((self.repo / 'ran').exists())

    def test_unsafe_index_selection(self):
        (self.repo / 'clippy.toml').write_text('x=false')
        for cmd in ['git commit -am test', 'git commit --all', 'git commit -- clippy.toml',
                    'git commit clippy.toml', 'git add . && git commit',
                    'GIT_INDEX_FILE=other git commit', 'git commit --pathspec-from-file=paths']:
            with self.subTest(cmd=cmd):
                self.hook(2, cmd)
        self.hook(0, 'git commit --amend --no-edit')
        self.hook(0, 'git commit -m "add a file"')
        (self.repo / '.git/index').write_bytes(b'broken')
        self.hook(2)

    def test_renamed_clone(self):
        self.repo = self.repo.rename(self.base / 'checkout')
        self.git('rm', '-q', 'docket.toml')
        self.stage('clippy.toml', 'x=false')
        self.fingerprint()

    def test_other_repo(self):
        self.stage('docket.toml', 'prefix="other"')
        self.commit('rename')
        self.stage('Cargo.toml', 'invalid')
        self.repo.rename(self.base / 'other')
        self.hook(0, 'git commit -am test', self.base / 'other')
        self.hook(0, 'git -C other commit', self.base)

    def test_lint_semantics(self):
        for text in [ROOT.replace('deny', 'warn'), ROOT.replace('unwrap_used = "deny"', ''),
                     ROOT.replace('priority = -1', 'priority = 0'),
                     ROOT.replace('[profile.release]', 'foo="allow"\n[profile.release]'),
                     'workspace.lints.clippy.unwrap_used="allow"',
                     'workspace = {lints={clippy={unwrap_used="allow"}}}',
                     ROOT.replace('true', 'false'), ROOT.replace('true', '1'),
                     ROOT + '[profile.dev.package.foo]\noverflow-checks=false',
                     ROOT + '[dependencies]\nx="1"\n[lints]\nworkspace=true',
                     'invalid = [']:
            with self.subTest(text=text):
                self.stage('Cargo.toml', text)
                self.hook(2)
        equivalent = '''workspace.lints.clippy = {all={priority=-1, level='warn'}, unwrap_used='deny'}
profile.release.overflow-checks=true # same settings
'''
        self.stage('Cargo.toml', equivalent)
        self.hook(0)
        self.stage('member/Cargo.toml', '')
        self.hook(2)
        self.git('restore', '--staged', '--worktree', 'member/Cargo.toml')
        self.git('rm', '-q', 'member/Cargo.toml')
        self.hook(2)

    def test_new_member(self):
        self.stage('new/src/lib.rs', 'pub fn example() {}')
        for text in ['', 'lints.workspace = 1', 'lints.workspace=false',
                     MEMBER + 'extra=true', MEMBER + '[workspace.lints]',
                     MEMBER + '[profile.test]\noverflow-checks=false']:
            with self.subTest(text=text):
                self.stage('new/Cargo.toml', text)
                self.hook(2)
        self.stage('new/Cargo.toml', MEMBER)
        self.hook(0)

    def test_dependencies(self):
        for version in ['1', '2', None]:
            deps = f'[dependencies]\nx="{version}"\n[target.\'cfg(unix)\'.dependencies]\ny="1"\n' if version else ''
            workspace = f'[workspace.dependencies]\nz="{version}"' if version else ''
            self.stage('Cargo.toml', ROOT + deps + workspace)
            self.stage('member/Cargo.toml', MEMBER + deps)
            self.stage('Cargo.lock', str(version))
            self.hook(0)
            self.commit('deps')

    def test_source(self):
        self.stage('src/lib.rs', '#[expect(clippy::float_arithmetic, reason = "pixels")]')
        self.hook(0)

    def test_add_mac_script(self):
        self.stage('scripts/mac/setup.sh', 'setup')
        self.hook(0)

    def test_modify_ordinary_script(self):
        script = self.stage('scripts/helper.sh', 'before')
        self.commit('scripts')
        script.write_text('after')
        for cmd in ['git commit -a', 'git commit -- scripts/helper.sh', 'git add . && git commit']:
            with self.subTest(cmd=cmd):
                self.hook(0, cmd)
        self.git('add', 'scripts/helper.sh')
        self.hook(0)

    def test_unlisted_paths(self):
        for path in ['scripts/sub/gate.sh', 'scripts/gate.sh.bak', 'scripts/sub/with\nnewline']:
            self.stage(path, 'key=1')
        self.hook(0)

    def test_gate_index_selection(self):
        gate = self.stage('scripts/gate.sh', 'before')
        self.commit('gate')
        gate.write_text('after')
        commands = ['git commit -a', 'git commit -- scripts/gate.sh', 'git add . && git commit']
        for cmd in commands:
            self.hook(2, cmd)
        self.git('add', 'scripts/gate.sh')
        digest = self.fingerprint()
        self.stage('scripts/helper.sh', 'helper')
        self.assertEqual(digest, self.fingerprint())
        self.answer(digest)
        for cmd in commands:
            self.hook(0, cmd)

    def test_script_renames(self):
        for path in GATE_SCRIPTS:
            with self.subTest(path=path):
                self.stage(path, 'before')
                self.commit('script')
                self.git('mv', path, 'scripts/other.sh')
                self.fingerprint()
                self.commit('move away')
                self.git('mv', 'scripts/other.sh', path)
                self.fingerprint()
                self.commit('move back')

    def test_tool_paths(self):
        for path in ['clippy.toml', '.clippy.toml', 'rustfmt.toml', '.rustfmt.toml',
                     'deny.toml', 'rust-toolchain', 'rust-toolchain.toml', 'mise.toml',
                     '.mise.toml', 'scripts/deny.toml', 'member/.clippy.toml', 'member/rustfmt.toml',
                     '.cargo/config.toml', 'guard/lints.floor.toml',
                     'guard/text-baseline.toml', 'guard/sub/with\nnewline', '.github/workflows/test.yml',
                     *GATE_SCRIPTS]:
            with self.subTest(path=path):
                self.stage(path, 'key=1')
                self.answer(self.fingerprint())
                self.hook(0)
                self.commit('add')
                self.stage(path, 'key=2')
                self.fingerprint()
                self.git('restore', '--staged', '--worktree', path)
                self.git('rm', '-q', path)
                self.fingerprint()
                self.commit('delete')

    def test_rename_copy_mode_and_symlink(self):
        self.git('mv', 'clippy.toml', 'ordinary')
        self.fingerprint()
        self.commit('move')
        self.stage('deny.toml', 'x = true')
        self.fingerprint()
        self.git('restore', '--staged', 'deny.toml')
        self.git('mv', 'ordinary', 'clippy.toml')
        self.fingerprint()
        self.commit('move back')
        self.git('update-index', '--chmod=+x', 'clippy.toml')
        self.fingerprint()
        (self.repo / 'clippy.toml').unlink()
        (self.repo / 'clippy.toml').symlink_to('deny.toml')
        self.git('add', 'clippy.toml')
        self.fingerprint()
        (self.repo / 'member/Cargo.toml').unlink()
        (self.repo / 'member/Cargo.toml').symlink_to('../Cargo.toml')
        self.git('add', 'member/Cargo.toml')
        self.assertIn('regular file', self.hook(2))

    def test_no_repo_programs(self):
        self.stage('clippy.toml', 'x=false')
        program = self.repo / 'docket'
        program.write_text('#!/bin/sh\ntouch ran\n')
        program.chmod(0o755)
        self.env['PATH'] = f'{self.repo}:{self.base}:/usr/bin:/bin'
        self.assertIn('installed docket', self.hook(2))
        self.assertFalse((self.repo / 'ran').exists())
        self.stage('clippy.toml', 'invalid')
        self.assertNotIn('question new', self.hook(2))

    def test_index_not_worktree(self):
        self.stage('Cargo.toml', ROOT.replace('deny', 'allow')).write_text(ROOT)
        self.assertIn('Cargo.toml', self.hook(2))
        self.stage('Cargo.toml', ROOT + '[dependencies]\nfoo="1"').write_text('bad =')
        self.hook(0)


if __name__ == '__main__':
    unittest.main()
