"""Shell guard rules for Docket ticket folders linked to a separate code repo.

Disposable repositories, a disposable HOME and XDG config, and made-up names only. Runs the real hook.
"""
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

from link_guard import PUBLISH_REFUSAL, PUSH_REFUSAL, UNKNOWN_CHECKOUT
from test_docket_owner import stub_paths
from test_roles import BUILD_REFUSAL, session

HOOK = Path(__file__).resolve().with_name('block-dangerous-shell.sh')
GIT = ['-c', 'user.name=Demo', '-c', 'user.email=demo@example.test', '-c', 'commit.gpgsign=false']
PUBLISH = '~/.claude/skills/dispatch/scripts/closeout.py publish demo-1'
FEATURE = 'git push origin feat/demo-1:feat/demo-1'
FORCE_FORMS = (
    'git push -f origin feat/demo-1:feat/demo-1',
    'git push --force origin feat/demo-1:feat/demo-1',
    'git push --force-with-lease origin feat/demo-1:feat/demo-1',
    'git push origin +feat/demo-1:feat/demo-1',
    'git push --mirror origin',
    'git push --delete origin feat/demo-1',
    'git push origin :feat/demo-1',
)


@unittest.skipUnless(shutil.which('shfmt'), 'shell guard tests require shfmt')
class LinkedFixture(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.home = Path(tmp.name).resolve()
        self.env = dict(HOME=str(self.home), PATH=os.environ['PATH'], XDG_RUNTIME_DIR=str(self.home),
                        XDG_CONFIG_HOME=str(self.home / 'xdg'),
                        MISE_DATA_DIR=os.getenv('MISE_DATA_DIR', str(Path.home() / '.local/share/mise')),
                        ASDF_DATA_DIR=os.getenv('ASDF_DATA_DIR', str(Path.home() / '.asdf')))
        stub_paths(self.home, self.env)
        self.code = self.repo('code')
        self.git(self.code, 'checkout', '-q', '-b', 'develop')
        self.git(self.code, 'branch', 'feat/demo-1')
        self.worktree = self.home / 'code-wt'
        self.git(self.code, 'worktree', 'add', '-q', str(self.worktree), 'feat/demo-1')
        self.tickets = self.repo('tickets')
        self.commit_docket(self.tickets, 'prefix = "demo"\ncode_repo = "../code"\nwork_branch = "develop"\n')
        self.plain = self.repo('plain')
        self.configure(self.tickets, self.plain)

    def repo(self, name):
        path = self.home / name
        subprocess.run(['git', 'init', '-q', '-b', 'main', str(path)], env=self.env, check=True)
        self.git(path, 'commit', '-q', '--allow-empty', '-m', 'init')
        return path

    def git(self, path, *args):
        subprocess.run(['git', *GIT, '-C', str(path), *args], env=self.env, check=True, capture_output=True)

    def commit_docket(self, path, text):
        (path / 'docket.toml').write_text(text)
        self.git(path, 'add', 'docket.toml')
        self.git(path, 'commit', '-q', '-m', 'docket')

    def configure(self, *paths):
        config = self.home / 'xdg/docket/config.toml'
        config.parent.mkdir(parents=True, exist_ok=True)
        config.write_text('repos = ' + json.dumps([str(p) for p in paths]) + '\n')

    def role(self, role=None, repo=None, **labels):
        if role is None and not labels:
            self.env.pop('HC_TERMINAL_ID', None)
            return
        session(self.home, repo or self.tickets, self.env, role, **labels)

    def invoke(self, command, cwd):
        payload = json.dumps({'cwd': str(cwd), 'tool_input': {'command': command}})
        return subprocess.run(['bash', HOOK], input=payload, env=self.env, text=True, capture_output=True)

    def check(self, command, cwd, code, reason=''):
        result = self.invoke(command, cwd)
        self.assertEqual(result.returncode, code, result.stderr)
        if reason:
            self.assertIn(reason, result.stderr)
        return result


class LinkedPush(LinkedFixture):
    def test_direct_push_refused_for_every_role(self):
        sessions = [
            ('no terminal', {}),
            ('build', dict(ticket='demo-1')),
            ('coordinator', dict(role='coordinator')),
            ('owner chat', dict(role='owner-chat')),
        ]
        # (command, the directory the command runs in, the reason when the linked rule is what refuses)
        commands = [
            (FEATURE, self.code, PUSH_REFUSAL),
            ('git push -u origin feat/demo-1:feat/demo-1', self.code, PUSH_REFUSAL),
            ('git push origin develop:develop', self.code, PUSH_REFUSAL),
            ('git push origin main:main', self.code, ''),
            (FEATURE, self.worktree, PUSH_REFUSAL),
            ('git -C ../code push origin feat/demo-1:feat/demo-1', self.tickets, PUSH_REFUSAL),
        ]
        for label, labels in sessions:
            for command, cwd, reason in commands:
                with self.subTest(role=label, command=command, cwd=cwd.name):
                    # The coordinator's terminal must sit where the command runs, or identity is conflict.
                    self.role(labels.get('role'), repo=cwd, **{k: v for k, v in labels.items() if k != 'role'})
                    # The owner chat, and a coordinator in a linked worktree (conflict), are refused by the
                    # role rules before the linked rule runs.
                    role_first = label == 'owner chat' or (label == 'coordinator' and cwd == self.worktree)
                    if label == 'build' and reason:
                        reason = BUILD_REFUSAL  # Builds are refused every push, linked or not.
                    self.check(command, cwd, 2, '' if role_first else reason)

    def test_force_forms_refused_in_linked_repo(self):
        self.role()
        for command in FORCE_FORMS:
            with self.subTest(command=command):
                self.check(command, self.code, 2)

    def test_unlinked_push_unchanged(self):
        self.role()
        self.check(FEATURE, self.plain, 0)
        self.check('git push -f origin feat/demo-1:feat/demo-1', self.plain, 2, 'agents may only push a named feature')
        self.check('git push origin main:main', self.plain, 2, 'main and master are protected')

    def test_unknown_checkout_refused_when_links_exist(self):
        self.role()
        self.check(f'git -C "$CODE" push origin feat/demo-1:feat/demo-1', self.tickets, 2, UNKNOWN_CHECKOUT)
        self.check(f'GIT_DIR={self.code}/.git git push origin feat/demo-1:feat/demo-1', self.plain, 2,
                   UNKNOWN_CHECKOUT)
        for option in (f'--git-dir {self.code}/.git', f'--git-dir={self.code}/.git', f'-c core.x=1',
                       f'--work-tree {self.code}'):
            with self.subTest(option=option):
                self.check(f'git {option} push origin feat/demo-1:feat/demo-1', self.plain, 2, UNKNOWN_CHECKOUT)

    def test_unknown_checkout_passes_without_links(self):
        self.configure(self.plain)
        self.role()
        self.check('git -C "$CODE" push origin feat/demo-1:feat/demo-1', self.plain, 0)


class LinkedPublish(LinkedFixture):
    # The build rule does not cover a build's helper terminal, so the linked rule decides.
    HELPER = dict(ticket='demo-1', scratch='1')

    def test_publish_only_from_repo_coordinator(self):
        for label, role, labels, code, reason in [
            ('coordinator', 'coordinator', {}, 0, ''),
            ('scoped coordinator', 'coordinator', {'scope': 'A'}, 2, PUBLISH_REFUSAL),
            ('build', None, {'ticket': 'demo-1'}, 2, BUILD_REFUSAL),
            ('helper terminal', None, self.HELPER, 2, PUBLISH_REFUSAL),
            ('owner chat', 'owner-chat', {}, 2, 'coordinator-only'),
        ]:
            with self.subTest(role=label):
                self.role(role, **labels)
                self.check(PUBLISH, self.tickets, code, reason)

    def test_publish_wrapped_forms_refused(self):
        self.role(None, **self.HELPER)
        script = '~/.claude/skills/dispatch/scripts/closeout.py'
        for command in (f'uv run {script} publish demo-1', f'nice -n 5 {PUBLISH}', f'env A=1 python3 {script} publish demo-1'):
            with self.subTest(command=command):
                self.check(command, self.tickets, 2, PUBLISH_REFUSAL)

    def test_publish_without_terminal_is_coordinator(self):
        self.role()
        self.check(PUBLISH, self.tickets, 0)

    def test_publish_unlinked_folder(self):
        self.role(None, **self.HELPER)
        self.check(PUBLISH, self.plain, 0)
        self.role(None, ticket='demo-1')
        self.check(PUBLISH, self.plain, 2, BUILD_REFUSAL)

    def test_publish_from_linked_path_by_cd_is_checked(self):
        self.role(None, **self.HELPER)
        self.check(f'cd {self.tickets} && {PUBLISH}', self.plain, 2, PUBLISH_REFUSAL)

    def test_publish_from_unknown_folder_refused_when_links_exist(self):
        self.role(None, **self.HELPER)
        self.check(f'cd "$FOLDER" && {PUBLISH}', self.plain, 2, UNKNOWN_CHECKOUT)


class LinkedConfigFailures(LinkedFixture):
    def test_missing_config_means_no_links(self):
        (self.home / 'xdg/docket/config.toml').unlink()
        self.role()
        self.check(FEATURE, self.plain, 0)

    def test_unreadable_config_refuses_everywhere(self):
        (self.home / 'xdg/docket/config.toml').write_text('repos = [\n')
        self.role()
        self.check(FEATURE, self.plain, 2, 'Docket config is unreadable')
        self.check(PUBLISH, self.plain, 2, 'Docket config is unreadable')

    def test_unreadable_ticket_docket_toml_refuses(self):
        self.commit_docket(self.tickets, 'code_repo = [\n')
        self.role()
        self.check(FEATURE, self.plain, 2, 'committed docket.toml of a listed ticket folder is unreadable')

    def test_incomplete_link_refuses(self):
        self.commit_docket(self.tickets, 'code_repo = "../code"\n')
        self.role()
        self.check(FEATURE, self.plain, 2, 'invalid link')

    def test_missing_code_repo_refuses(self):
        self.commit_docket(self.tickets, 'code_repo = "../gone"\nwork_branch = "develop"\n')
        self.role()
        self.check(FEATURE, self.plain, 2, 'linked code repo is missing')

    def test_listed_folder_missing_refuses(self):
        self.configure(self.tickets, self.plain, self.home / 'gone')
        self.role()
        self.check(FEATURE, self.plain, 2, 'a folder listed in the Docket config is missing')

    def test_ambiguous_match_refuses_that_checkout_only(self):
        twin = self.repo('twin')
        self.commit_docket(twin, 'code_repo = "../code"\nwork_branch = "develop"\n')
        self.configure(self.tickets, twin, self.plain)
        self.role()
        self.check(FEATURE, self.code, 2, 'two ticket folders link this checkout')
        self.check(FEATURE, self.plain, 0)


if __name__ == '__main__':
    unittest.main()
