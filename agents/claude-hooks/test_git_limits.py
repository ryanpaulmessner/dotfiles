"""A hung, slow or missing git, stood in on PATH, against the real shell and file-write hooks."""
import json
import os
from pathlib import Path
import runpy
import shutil
import subprocess
import sys
import tempfile
import time
import unittest

from test_docket_owner import stub_paths

HOOKS = Path(__file__).resolve().parent
SHELL = HOOKS / 'block-dangerous-shell.sh'
FILE_WRITE = HOOKS / 'block-file-write.py'
GIT = shutil.which('git')
EXAMPLE = 'docs/demo-abc-short-name'
UNCLEAR = 'ask the owner through a docket question'


@unittest.skipUnless(shutil.which('shfmt') and GIT, 'git limit tests require shfmt and git')
class GitLimits(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        tmp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(tmp.cleanup)
        cls.home = Path(tmp.name)
        cls.repo = cls.home / 'configured'
        cls.scratch = cls.home / 'scratch'
        # Built from scratch, so no inherited GIT_* variable can redirect the fixtures' git.
        cls.env = dict(HOME=tmp.name, PATH=os.environ['PATH'], XDG_RUNTIME_DIR=tmp.name,
                       MISE_DATA_DIR=os.getenv('MISE_DATA_DIR', str(Path.home() / '.local/share/mise')),
                       ASDF_DATA_DIR=os.getenv('ASDF_DATA_DIR', str(Path.home() / '.asdf')))
        stub_paths(cls.home, cls.env)
        config = cls.home / '.config/docket/config.toml'
        config.parent.mkdir(parents=True)
        config.write_text('repos = ["~/configured"]\n')
        for repo in (cls.repo, cls.scratch):
            subprocess.run([GIT, 'init', '-q', repo], env=cls.env, check=True)
        (cls.repo / 'docket.toml').write_text('prefix = "demo"\n')
        # The stand-in logs each call, then hangs or waits STAND_IN seconds and hands over to the real git.
        # Its mode is not a GIT_* variable: docket-owner.py strips those before calling git.
        stand_in = cls.home / 'stand-in'
        stand_in.mkdir()
        (stand_in / 'git').write_text(f'''#!/bin/sh
echo "$*" >> "$HOME/git-calls"
case "$STAND_IN" in
    hang) exec sleep 30 ;;
    '') ;;
    *) sleep "$STAND_IN" ;;
esac
exec {GIT} "$@"
''')
        (stand_in / 'git').chmod(0o755)
        cls.stand_in = dict(cls.env, PATH=f'{stand_in}:{cls.env["PATH"]}')

    def setUp(self):
        self.calls = self.home / 'git-calls'
        self.calls.write_text('')

    def git_env(self, mode):
        return dict(self.stand_in, STAND_IN=mode)

    def run_hook(self, hook, payload, env):
        argv = [SHELL] if hook == SHELL else [sys.executable, '-I', hook]
        start = time.monotonic()
        result = subprocess.run(argv, cwd=self.home, env=env, text=True, capture_output=True,
                                input=json.dumps(payload), timeout=40)
        return result, time.monotonic() - start

    def shell(self, command, env, cwd=None):
        return self.run_hook(SHELL, {'cwd': str(cwd or self.repo), 'tool_input': {'command': command}}, env)

    def write(self, path, env, cwd=None):
        return self.run_hook(FILE_WRITE, {'hook_event_name': 'PreToolUse', 'cwd': str(cwd or self.repo),
                                          'tool_name': 'Write', 'tool_input': {'file_path': path, 'content': ''}},
                             env)

    def assertVerdict(self, outcome, code, refusal=''):
        result, _ = outcome
        self.assertEqual(result.returncode, code, result.stderr)
        self.assertIn(refusal, result.stderr)

    def test_hung_git_refuses_push_naming_git(self):
        # The linked-repo check asks git first and refuses with its own limit.
        result, elapsed = self.shell('git push origin demo-1:demo-1', self.git_env('hang'))
        self.assertEqual(result.returncode, 2, result.stderr)
        self.assertIn('BLOCKED: git did not answer within 2 seconds, so the guard could not tell whether a repo is linked',
                      result.stderr)
        self.assertLess(elapsed, 4)

    def test_linked_repo_lookups_share_one_git_limit(self):
        config = self.home / '.config/docket/config.toml'
        original = config.read_text()
        self.addCleanup(config.write_text, original)
        config.write_text('repos = ["~/configured", "~/configured", "~/configured"]\n')
        result, elapsed = self.shell('git push origin demo-1:demo-1', self.git_env('0.9'))
        self.assertEqual(result.returncode, 2, result.stderr)
        self.assertIn('git did not answer within 2 seconds', result.stderr)
        self.assertLess(elapsed, 4)

    def test_hung_git_refuses_record_write_naming_git(self):
        result, elapsed = self.write('questions/a', self.git_env('hang'))
        self.assertEqual(result.returncode, 2, result.stderr)
        self.assertIn('BLOCKED: git did not answer within 2 seconds', result.stderr)
        self.assertLess(elapsed, 3.5)

    def test_record_lookups_share_one_git_limit(self):
        # Each lookup answers within 2 seconds, but the checkout, scratch and configured-repo lookups together don't.
        result, elapsed = self.write('questions/a', self.git_env('1.2'), cwd=self.scratch)
        self.assertEqual(result.returncode, 2, result.stderr)
        self.assertIn('BLOCKED: git did not answer within 2 seconds', result.stderr)
        self.assertLess(elapsed, 3)
        self.assertEqual(len(self.calls.read_text().splitlines()), 2, self.calls.read_text())

    def test_pushes_share_one_git_limit(self):
        result, _ = self.shell('git push origin demo-1:demo-1 && git push origin demo-2:demo-2', self.git_env('0.7'))
        self.assertEqual(result.returncode, 2, result.stderr)
        self.assertIn('git did not answer within 1 second', result.stderr)

    def test_hung_git_refuses_shell_record_write_naming_git(self):
        result, elapsed = self.shell('touch questions/a', self.git_env('hang'))
        self.assertEqual(result.returncode, 2, result.stderr)
        self.assertIn('BLOCKED: git did not answer within 2 seconds', result.stderr)
        self.assertNotIn(UNCLEAR, result.stderr)
        self.assertLess(elapsed, 3)

    def test_slow_git_keeps_verdicts(self):
        env = self.git_env('0.2')
        self.assertVerdict(self.shell('git push origin demo-1:demo-1', env), 0)
        self.assertVerdict(self.shell('git push origin docs/guide:docs/guide', env), 2, EXAMPLE)
        self.assertVerdict(self.shell('git push origin feat-x:feat-x', env, cwd=self.scratch), 0)
        self.assertVerdict(self.write('questions/a', env), 2, UNCLEAR)
        self.assertVerdict(self.write('questions/a', env, cwd=self.scratch), 0)
        self.assertVerdict(self.write('README.md', env), 0)
        self.assertVerdict(self.shell('touch questions/a', env), 2, UNCLEAR)
        self.assertVerdict(self.shell('touch questions/a', env, cwd=self.scratch), 0)
        self.assertTrue(self.calls.read_text(), 'the stand-in git was never called')

    def test_missing_git(self):
        tools = self.home / 'no-git'
        tools.mkdir()
        self.addCleanup(shutil.rmtree, tools)
        for name in ('bash', 'cat', 'dirname', 'jq', 'python3', 'sh', 'sed', 'echo', 'grep', 'shfmt'):
            (tools / name).symlink_to(shutil.which(name))
        env = dict(self.env, PATH=f'{self.home}:{tools}')
        self.assertVerdict(self.write('questions/a', env), 2, UNCLEAR)
        self.assertVerdict(self.write('questions/a', env, cwd=self.scratch), 2, UNCLEAR)
        self.assertVerdict(self.shell('touch questions/a', env), 2, UNCLEAR)
        # A listed ticket folder may link this repo, and without git nobody can tell.
        self.assertVerdict(self.shell('git push origin docs/guide:docs/guide', env), 2,
                           'committed docket.toml of a listed ticket folder is unreadable')

    # Every docket-owner status keeps its message; only the git timeout (status 6) is new.
    def refusal(self, command, env=None, cwd=None):
        result, _ = self.shell(command, env or self.env, cwd)
        self.assertEqual(result.returncode, 2, result.stderr)
        return result.stderr

    def test_shell_wording_matches_git_limit(self):
        # block-dangerous-shell.sh hard-codes the number in its message; keep it equal to the hook's limit.
        self.assertEqual(runpy.run_path(str(FILE_WRITE.with_name('docket-owner.py')))['GIT_LIMIT'], 2)

    def test_status_1_generic(self):
        self.assertEqual(self.refusal('docket go demo-1 --owner'),
                         'BLOCKED: Owner action or unclear target: ask the owner through a docket question.\n'
                         'Command: docket go demo-1 --owner\n')

    def test_status_3_unknown_destination(self):
        command = "python -c \"open(dest, 'w').write('questions/q.md')\""
        self.assertIn('The guard could not tell where this script writes.', self.refusal(command))

    def test_status_4_approval_write(self):
        self.assertIn('Approvals come only from the owner selecting Approve', self.refusal('touch .git/docket/approvals/a'))

    def test_status_5_query_failure(self):
        env = dict(self.env, FAILURE='old')
        self.assertEqual(self.refusal('docket note demo-1 hi', env),
                         'BLOCKED: Check docket guard paths --json and run task docket:install if outdated.\n'
                         'Command: docket note demo-1 hi\n')


if __name__ == '__main__':
    unittest.main()
