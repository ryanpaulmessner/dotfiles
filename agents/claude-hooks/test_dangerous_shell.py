#!/usr/bin/env python3
"""Cases for block-dangerous-shell.sh, run through the real hook."""

import json
import os
import subprocess
import unittest

HOOK = os.path.join(os.path.dirname(os.path.abspath(__file__)), "block-dangerous-shell.sh")


def run(command):
    payload = json.dumps({"cwd": os.path.expanduser("~"), "tool_input": {"command": command}})
    return subprocess.run(["bash", HOOK], input=payload, text=True, capture_output=True).returncode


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
