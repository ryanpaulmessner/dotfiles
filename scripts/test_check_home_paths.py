#!/usr/bin/env python3
"""Tests for check_home_paths.py: staged absolute home paths fail, other spellings pass."""

import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

CHECK = Path(__file__).resolve().parent / "check_home_paths.py"

# Assembled from pieces so this file never contains the pattern it checks for.
HOME_LINE = "/" + "home" + "/someone/dev/x"
MAC_LINE = "/" + "Users" + "/someone/x"

ALLOWED = [
    "~/dev/x",
    "$HOME/dev/x",
    "/home/",
    "/usr/share",
    "/tmp/claude-1000/scratch",
    "/tmp/tmpabc/home/config/routine-backup/config.toml",
    "/home/linuxbrew/.linuxbrew/bin/brew",
]


def scratch_env():
    # Scratch Git subprocesses must not inherit a caller's GIT_* (a hook sets GIT_DIR).
    return {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}


class StagedHomePathTest(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.repo = Path(self._tmp.name)
        subprocess.run(["git", "init", "-q", str(self.repo)], check=True, env=scratch_env())

    def tearDown(self):
        self._tmp.cleanup()

    def stage(self, name, text):
        (self.repo / name).write_text(text)
        subprocess.run(["git", "-C", str(self.repo), "add", name], check=True, env=scratch_env())

    def run_check(self):
        return subprocess.run(
            [sys.executable, "-B", str(CHECK)],
            cwd=self.repo,
            env=scratch_env(),
            capture_output=True,
            text=True,
        )

    def test_staged_home_path_fails_and_names_file_and_line(self):
        self.stage("notes.md", "first line\nrun " + HOME_LINE + "\n")
        result = self.run_check()
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertIn("notes.md:2", result.stdout + result.stderr)

    def test_staged_mac_home_path_fails(self):
        self.stage("mac.md", MAC_LINE + "\n")
        result = self.run_check()
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertIn("mac.md:1", result.stdout + result.stderr)

    def test_allowed_spellings_pass(self):
        self.stage("ok.md", "\n".join(ALLOWED) + "\n")
        result = self.run_check()
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)


if __name__ == "__main__":
    unittest.main()
