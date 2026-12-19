import json
import os
from pathlib import Path
import stat
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
FRAGMENT = json.loads((ROOT / 'agents/pi/settings.json').read_text())
PACKAGES = ['npm:pi-subagents', {'name': 'local', 'enabled': True}]
STATE = {'lastChangelogVersion': '0.9.1', 'extensionChangelogVersions': {'pi-jev-eye': '1.2.0'}}


class PiSettings(unittest.TestCase):
    def setUp(self):
        home = tempfile.TemporaryDirectory()
        self.addCleanup(home.cleanup)
        self.home = Path(home.name)
        self.agent = self.home / '.pi/agent'
        self.agent.mkdir(parents=True)
        self.path = self.agent / 'settings.json'

    def run_script(self, *args):
        return subprocess.run([sys.executable, '-B', ROOT / 'scripts/pi-settings.py', *args],
                              env=dict(os.environ, HOME=str(self.home)), text=True, capture_output=True)

    def invoke(self, *args):
        run = self.run_script(*args)
        self.assertEqual(run.returncode, 0, run.stderr)
        return run.stdout

    def write_live(self, data):
        self.path.write_text(json.dumps(data, indent=4) + '\n')
        self.path.chmod(0o600)

    def test_skips_when_pi_is_not_installed(self):
        for child in self.agent.iterdir():
            child.unlink()
        self.agent.rmdir()
        self.agent.parent.rmdir()
        run = self.run_script()
        self.assertEqual(run.returncode, 0, run.stderr)
        self.assertIn('Pi settings: skipped', run.stdout)
        self.assertFalse((self.home / '.pi').exists())

    def test_creates_missing_file_with_owned_keys_only_at_0600(self):
        self.invoke()
        self.assertEqual(json.loads(self.path.read_text()), FRAGMENT)
        self.assertEqual(stat.S_IMODE(self.path.stat().st_mode), 0o600)

    def test_sets_owned_keys_and_keeps_everything_else_by_value(self):
        live = {'packages': PACKAGES, **STATE, 'defaultModel': 'old-model',
                'theme': 'dark', 'someFutureKey': {'nested': [1, 2, None]}}
        self.write_live(live)
        self.invoke()
        result = json.loads(self.path.read_text())
        self.assertEqual({key: result[key] for key in FRAGMENT}, FRAGMENT)
        self.assertEqual(result['packages'], PACKAGES)
        for key, value in STATE.items():
            self.assertEqual(result[key], value)
        self.assertEqual(result['someFutureKey'], {'nested': [1, 2, None]})
        self.assertEqual(stat.S_IMODE(self.path.stat().st_mode), 0o600)

    def test_matching_values_do_not_rewrite_the_file(self):
        live = {**FRAGMENT, 'packages': PACKAGES, **STATE}
        raw = json.dumps(live, indent=4, sort_keys=True)  # deliberately not the script's format
        self.path.write_text(raw)
        self.path.chmod(0o600)
        os.utime(self.path, ns=(1_000_000_000, 1_000_000_000))
        before = self.path.stat()
        out = self.invoke()
        after = self.path.stat()
        self.assertEqual(self.path.read_text(), raw)
        self.assertEqual(after.st_mtime_ns, before.st_mtime_ns)
        # An atomic replace would change the inode even if mtime were restored.
        self.assertEqual(after.st_ino, before.st_ino)
        self.assertIn('current', out)

    def test_invalid_or_non_object_json_is_refused_and_left_alone(self):
        for raw in ('{"theme": "x",', '[]', '"text"'):
            with self.subTest(raw=raw):
                self.path.write_text(raw)
                run = self.run_script()
                self.assertNotEqual(run.returncode, 0)
                self.assertIn(str(self.path), run.stderr)
                self.assertEqual(self.path.read_text(), raw)

    def test_check_passes_when_owned_values_match(self):
        self.write_live({**FRAGMENT, 'packages': PACKAGES, **STATE})
        run = self.run_script('--check')
        self.assertEqual(run.returncode, 0, run.stderr)

    def test_check_names_a_drifted_owned_key(self):
        self.write_live({**FRAGMENT, 'theme': 'dark', 'packages': PACKAGES})
        run = self.run_script('--check')
        self.assertNotEqual(run.returncode, 0)
        self.assertIn('theme', run.stderr)
        self.assertIn('task pi:settings', run.stderr)

    def test_check_names_a_missing_owned_key(self):
        live = dict(FRAGMENT)
        del live['quietStartup']
        self.write_live(live)
        run = self.run_script('--check')
        self.assertNotEqual(run.returncode, 0)
        self.assertIn('quietStartup', run.stderr)

    def test_check_ignores_packages_and_pi_state(self):
        self.write_live({**FRAGMENT, 'packages': ['something-else'], 'lastChangelogVersion': '0.0.1',
                         'extensionChangelogVersions': {}})
        run = self.run_script('--check')
        self.assertEqual(run.returncode, 0, run.stderr)


if __name__ == '__main__':
    unittest.main()
