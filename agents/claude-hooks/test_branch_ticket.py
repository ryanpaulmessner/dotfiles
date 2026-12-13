"""Exercise the shell hook with inert push commands against scratch repositories."""
import json
import os
from pathlib import Path
import subprocess
import tempfile
import unittest

HOOK = Path(__file__).resolve().with_name('block-dangerous-shell.sh')
EXAMPLE = 'docs/demo-abc-short-name'


class BranchTicket(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.home = Path(tmp.name)
        self.repo = self.home / 'repo'
        # Commit hooks export GIT_* variables that can redirect even git init.
        self.env = {'HOME': str(self.home), 'PATH': os.environ['PATH']}
        subprocess.run(['git', 'init', '-q', 'repo'], cwd=self.home, env=self.env, check=True)
        (self.repo / 'docket.toml').write_text('prefix = "demo"\n')

    def check(self, command, code, reason=''):
        result = subprocess.run([HOOK], cwd=self.home, env=self.env, text=True, capture_output=True,
                                input=json.dumps({'cwd': str(self.repo), 'tool_input': {'command': command}}))
        self.assertEqual(result.returncode, code, result.stderr)
        self.assertIn(reason, result.stderr)

    def test_ticket_required(self):
        for push in ('git push origin', 'git push -u origin', 'git push --set-upstream origin'):
            with self.subTest(push=push):
                self.check(f'{push} docs/demo-7zo.15-guide:docs/demo-7zo.15-guide', 0)
                self.check(f'{push} docs/guide:docs/guide', 2, EXAMPLE)

    def test_wrong_prefix(self):
        self.check('git push origin docs/other-123:docs/other-123', 2, EXAMPLE)

    def test_pr_assets_exempt(self):
        self.check('git push origin pr-assets:pr-assets', 0)

    def test_without_docket(self):
        (self.repo / 'docket.toml').unlink()
        self.check('git push origin docs/guide:docs/guide', 0)

    def test_unknown_repo(self):
        self.check('git -C "$REPO" push origin docs/guide:docs/guide', 0)

    def test_wrapper_rejects_multiple_refspecs(self):
        self.check('git push origin demo-1:demo-1 demo-2:demo-2', 2, 'destination spelled out')

    def test_each_push_checked(self):
        good = 'git push origin demo-1:demo-1'
        bad = 'git push origin docs/guide:docs/guide'
        self.check(f'{good} && {bad}', 2, EXAMPLE)
        self.check(f'{bad} && {good}', 2, EXAMPLE)
        self.check(f'{good} && git push origin demo-2:demo-2', 0)


if __name__ == '__main__':
    unittest.main()
