import json
import os
from pathlib import Path
import stat
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
MAC = sys.platform == 'darwin'
FRAGMENT = json.loads((ROOT / 'agents/pi' / ('settings.mac.json' if MAC else 'settings.json')).read_text())
HOUSE_GUARD = '../../dev/skills/pi/house-guard' if MAC else '../../dev/utils/skills/pi/house-guard'
TODAY = [HOUSE_GUARD, 'npm:pi-subagents@0.69.0', 'npm:@bismawy/pi-jev-eye@0.2.1', 'npm:pi-jev-compaction@1.0.0',
         'npm:pi-jev-lens@0.5.2', 'npm:pi-jev@0.7.0', 'npm:@each1024/pi-jev-route@1.0.6']
PI_DEFAULT_TOOLS = ['read', 'bash', 'edit', 'write']
UNOWNED = {'extensions': ['./local-ext.ts'], 'enabledModels': ['anthropic/*']}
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
        live = {**UNOWNED, **STATE, 'defaultModel': 'old-model',
                'theme': 'dark', 'someFutureKey': {'nested': [1, 2, None]}}
        self.write_live(live)
        self.invoke()
        result = json.loads(self.path.read_text())
        self.assertEqual({key: result[key] for key in FRAGMENT}, FRAGMENT)
        for key, value in UNOWNED.items():
            self.assertEqual(result[key], value)
        for key, value in STATE.items():
            self.assertEqual(result[key], value)
        self.assertEqual(result['someFutureKey'], {'nested': [1, 2, None]})
        self.assertEqual(stat.S_IMODE(self.path.stat().st_mode), 0o600)

    def test_matching_values_do_not_rewrite_the_file(self):
        live = {**FRAGMENT, **UNOWNED, **STATE}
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
        self.write_live({**FRAGMENT, **UNOWNED, **STATE})
        run = self.run_script('--check')
        self.assertEqual(run.returncode, 0, run.stderr)

    def test_check_names_a_drifted_owned_key(self):
        self.write_live({**FRAGMENT, 'theme': 'other', **UNOWNED})
        run = self.run_script('--check')
        self.assertNotEqual(run.returncode, 0)
        self.assertIn('theme', run.stderr)
        self.assertIn('task pi:settings', run.stderr)

    def test_check_names_a_missing_owned_key(self):
        live = dict(FRAGMENT)
        del live['defaultProvider']
        self.write_live(live)
        run = self.run_script('--check')
        self.assertNotEqual(run.returncode, 0)
        self.assertIn('defaultProvider', run.stderr)

    def test_check_ignores_unowned_keys_and_pi_state(self):
        self.write_live({**FRAGMENT, **UNOWNED, 'lastChangelogVersion': '0.0.1', 'extensionChangelogVersions': {}})
        run = self.run_script('--check')
        self.assertEqual(run.returncode, 0, run.stderr)
        self.assertIn('Pi settings: current', run.stdout)

    @unittest.skipIf(MAC, 'the Omarchy settings are not used on macOS')
    def test_todays_seven_packages_become_house_guard_only_with_search_tools(self):
        self.write_live({'packages': TODAY, **STATE, **UNOWNED})
        self.invoke()
        result = json.loads(self.path.read_text())
        self.assertEqual(result['packages'], [HOUSE_GUARD])
        self.assertEqual(sorted(result['defaultTools']), sorted(PI_DEFAULT_TOOLS + ['grep', 'find', 'ls']))
        for key, value in {**STATE, **UNOWNED}.items():
            self.assertEqual(result[key], value)
        self.assertEqual(self.invoke('--check').strip(), 'Pi settings: current')

    @unittest.skipIf(MAC, 'the Omarchy settings are not used on macOS')
    def test_omarchy_and_superwhisper_skills_are_excluded(self):
        self.write_live({'packages': TODAY, 'skills': ['./my-skills'], **STATE})
        self.invoke()
        result = json.loads(self.path.read_text())
        self.assertEqual(result['skills'], ['!skills/omarchy*', '!skills/superwhisper'])

    @unittest.skipUnless(MAC, 'the macOS settings are not used elsewhere')
    def test_mac_keeps_its_packages_and_leaves_tools_and_skills_alone(self):
        # Only the skills checkout path changes: an absolute path would put a home folder in a public repo.
        packages = [str(self.home / 'dev/skills/pi/house-guard') if p == HOUSE_GUARD else p
                    for p in FRAGMENT['packages']]
        live = {**FRAGMENT, 'packages': packages, 'defaultTools': ['read'], 'skills': ['./mine'], **STATE, **UNOWNED}
        self.write_live(live)
        self.invoke()
        self.assertEqual(json.loads(self.path.read_text()), {**live, 'packages': FRAGMENT['packages']})
        self.assertGreater(len(FRAGMENT['packages']), 1)
        self.assertIn(HOUSE_GUARD, FRAGMENT['packages'])
        self.assertEqual((self.agent / HOUSE_GUARD).resolve(),
                         (self.home / 'dev/skills/pi/house-guard').resolve())

    def test_check_reports_an_extra_package(self):
        self.write_live({**FRAGMENT, 'packages': [HOUSE_GUARD, 'npm:pi-jev@0.7.0']})
        run = self.run_script('--check')
        self.assertNotEqual(run.returncode, 0)
        self.assertIn('packages', run.stderr)
        self.assertIn('task pi:settings', run.stderr)

    @unittest.skipIf(MAC, 'the Omarchy settings are not used on macOS')
    def test_check_reports_a_missing_tool(self):
        self.write_live({**FRAGMENT, 'defaultTools': [t for t in FRAGMENT['defaultTools'] if t != 'ls']})
        run = self.run_script('--check')
        self.assertNotEqual(run.returncode, 0)
        self.assertIn('defaultTools', run.stderr)

    def test_check_notes_installed_npm_packages_the_list_does_not_load(self):
        self.write_live(FRAGMENT)
        npm = self.agent / 'npm'
        npm.mkdir()
        (npm / 'package.json').write_text(json.dumps({'dependencies': {'pi-jev': '^0.7.0', '@each1024/pi-jev-route': '^1.0.6'}}))
        run = self.run_script('--check')
        self.assertEqual(run.returncode, 0, run.stderr)
        self.assertIn('Pi settings: current', run.stdout)
        self.assertIn('not loaded', run.stdout)
        self.assertIn('@each1024/pi-jev-route, pi-jev', run.stdout)

    def test_unreadable_npm_manifest_is_a_note_not_a_failure(self):
        self.write_live(FRAGMENT)
        (self.agent / 'npm').mkdir()
        (self.agent / 'npm/package.json').write_text('{')
        out = self.invoke('--check')
        self.assertIn('could not read', out)
        self.assertIn('Pi settings: current', out)

    def test_check_has_no_npm_note_without_npm_installs(self):
        self.write_live(FRAGMENT)
        self.assertNotIn('not loaded', self.invoke('--check'))


if __name__ == '__main__':
    unittest.main()
