#!/usr/bin/env python3
"""Cases for block-dangerous-shell.sh, run through the real hook."""

import json
import os
import subprocess
import tempfile
import unittest

HOOK = os.path.join(os.path.dirname(os.path.abspath(__file__)), "block-dangerous-shell.sh")


def run(command):
    payload = json.dumps({"cwd": os.path.expanduser("~"), "tool_input": {"command": command}})
    return subprocess.run(["bash", HOOK], input=payload, text=True, capture_output=True).returncode


class RefusalText(unittest.TestCase):
    def test_script_destination(self):
        ordinary = 'Owner action or unclear target: ask the owner through a docket question.'
        unclear = ('The guard could not tell where this script writes. Write the file with the file tool '
                   'or split the command so the destination is a literal path.')
        with tempfile.TemporaryDirectory() as home:
            env = dict(HOME=home, PATH=os.environ['PATH'], XDG_RUNTIME_DIR=home)
            for command, message in [
                ("python -c \"open(dest, 'w').write('questions/q.md')\"", unclear),
                ("python -c \"dest = '.git/docket/build-limit'; dest.unlink()\"", unclear),
                ("python -c \"Path(dest).touch() # steps/s\"", unclear),
                ("python -c \"open('questions/q.md',\"", unclear),
                ("python - <<'PY'\nopen(dest, 'a') # docket/config.toml\nPY", unclear),
                ("node -e \"fs.writeFileSync('questions/q.md', data)\"", unclear),
                ("python -c \"os.system('touch questions/q.md')\"", unclear),
                ("python -c \"subprocess.run('touch steps/s', shell=True)\"", unclear),
                ("python -c \"open('questions/q.md', 'w')\"", ordinary),
                ('docket go demo-1 --owner', ordinary),
                ('git reset --hard', 'git reset --hard destroys worktree state.'),
            ]:
                with self.subTest(command=command):
                    payload = json.dumps({'cwd': home, 'tool_input': {'command': command}})
                    result = subprocess.run(['bash', HOOK], input=payload, env=env, text=True, capture_output=True)
                    self.assertEqual(result.returncode, 2)
                    self.assertEqual(result.stderr, f'BLOCKED: {message}\nCommand: {command}\n')


class HcRm(unittest.TestCase):
    def test_terminal_removal_passes(self):
        for command in [
            "hc rm t130",
            "hc kill t130 && hc rm t130",
            "for t in a b; do hc rm $t; done",
            "for t in t13{0..4}; do hc kill $t && hc rm $t; done",
            'for t in a b; do hc rm "${t}"; done',
        ]:
            with self.subTest(command=command):
                self.assertEqual(run(command), 0)

    def test_file_removal_is_still_refused(self):
        for command in [
            "rm x",
            "for f in a b; do rm $f; done",
            "hc rm t130; rm x",
            "hc rm $t x",
            "hc rm $(cat list)",
        ]:
            with self.subTest(command=command):
                self.assertEqual(run(command), 2)


if __name__ == "__main__":
    unittest.main()
