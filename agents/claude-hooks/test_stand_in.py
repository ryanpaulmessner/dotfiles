"""Stand-in programs for the hook tests.

macOS checks every new executable the first time it runs. On a busy machine that check takes longer than the guards wait
for docket or hc, so tests failed at random. Each stand-in is therefore a link to one shared script that has already run.
The script reads its commands from a text file beside the link.
"""
from functools import cache
import os
from pathlib import Path
import re
import subprocess
import tempfile
import unittest


@cache
def shared_script():
    folder = tempfile.TemporaryDirectory()  # The cache keeps it until the test process ends.
    script = Path(folder.name).resolve() / 'stand-in'
    script.write_text('#!/bin/sh\n. "$0.body"\n')
    # Read-only, so a test that writes to a stand-in's path fails instead of changing every stand-in.
    script.chmod(0o555)
    script.with_name('stand-in.body').write_text('exit 0\n')
    subprocess.run([script], check=True)
    return script, folder


def stand_in(path, body):
    """Put a program on disk that runs `body` with sh. Call it again to replace the body."""
    path = Path(path)
    path.with_name(f'{path.name}.body').write_text(f'{body}\n')
    if not path.is_symlink():
        path.symlink_to(shared_script()[0])


class StandIn(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.home = Path(tmp.name)
        self.env = dict(os.environ, PATH=f'{self.home}:{os.environ["PATH"]}')

    def run_tool(self, *args):
        result = subprocess.run(['tool', *args], env=self.env, text=True, capture_output=True, input='in')
        return result.returncode, result.stdout

    def test_arguments_input_and_status(self):
        stand_in(self.home / 'tool', 'echo "$#:$*:$(cat)"\nexit 3')
        self.assertEqual(self.run_tool('a b', 'c'), (3, '2:a b c:in\n'))

    def test_replacing_one_leaves_others_alone(self):
        stand_in(self.home / 'tool', 'echo first')
        stand_in(self.home / 'other', 'echo other')
        stand_in(self.home / 'tool', 'exec echo second')
        self.assertEqual(self.run_tool(), (0, 'second\n'))
        self.assertEqual(subprocess.check_output([self.home / 'other'], text=True), 'other\n')
        with self.assertRaises(PermissionError):
            (self.home / 'tool').write_text('#!/bin/sh\n')

    def test_tests_use_stand_ins(self):
        # Neither exception runs: one is a config file, the other a program in the repo that the guard must ignore.
        allowed = {('test_lint_approval.py', 'program'), ('test_lint_approval.py', 'path')}
        for file in Path(__file__).parent.glob('test_*.py'):
            for name in re.findall(r'(\S+)\.chmod\(0o755\)', file.read_text()):
                self.assertIn((file.name, name), allowed, 'Use stand_in() for a program that a test runs.')


if __name__ == '__main__':
    unittest.main()
