"""Exercise the shell hook with inert command strings and an isolated approval store."""
import json
import os
from pathlib import Path
import subprocess
import tempfile
import unittest

HOOK = Path(__file__).resolve().with_name('block-dangerous-shell.sh')
URL = 'https://github.com/example/project/pull/42'


class MergeApproval(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.home = Path(tmp.name)
        self.switch = self.home / '.config/docket/require-merge-approval'
        self.switch.parent.mkdir(parents=True)
        self.switch.touch()
        docket = self.home / 'docket'
        docket.write_text('#!/bin/sh\n[ "$*" = "question ls --json" ] || exit 1\ncat questions.json\n')
        docket.chmod(0o755)
        self.questions = self.home / 'questions.json'
        self.questions.write_text('[]')

    def check(self, command, code, reason=''):
        result = subprocess.run([HOOK], cwd=self.home, text=True, capture_output=True,
                                env={'HOME': str(self.home), 'PATH': f'{self.home}:{os.environ["PATH"]}'},
                                input=json.dumps({'tool_input': {'command': command}}))
        self.assertEqual(result.returncode, code, result.stderr)
        self.assertIn(reason, result.stderr)

    def test_joined_words_require_approval(self):
        for spelling in ("gh p'r' merge", "gh pr 'mer'ge", 'gh pr mer\\\nge',
                         'g"h" p\\r m"er"ge', 'g\\\nh pr merge'):
            with self.subTest(spelling=spelling):
                self.check(f'{spelling} {URL}', 2, f'No accepted confirm question for {URL}')

    def test_approved(self):
        self.questions.write_text(json.dumps([dict(kind='confirm', status='answered',
                                                   answer='accept', evidence=[URL])]))
        self.check(f"gh pr merge --auto '{URL}' -d", 0)
        self.check(f"g'h' p'r' mer'ge' {URL}", 0)

    def test_bad_quotes(self):
        self.check("g'h' p'r' mer'ge' '42", 2, 'gh pr merge')

    def test_unclear_merge(self):
        for command in ('gh pr "$action" 42', 'gh "$group" merge 42',
                        'bash -c "gh p\'r\' merge 42"', 'echo `gh pr merge 42`'):
            with self.subTest(command=command):
                self.check(command, 2, 'gh pr merge')

    def test_unrelated_command(self):
        self.check('cd .; gh pr view 42 --json mergeStateStatus', 0)

    def test_disabled(self):
        self.switch.unlink()
        self.check(f'gh pr merge {URL}', 0)


if __name__ == '__main__':
    unittest.main()
