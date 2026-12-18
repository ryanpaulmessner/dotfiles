import configparser
import getpass
import os
import plistlib
import shutil
import socket
import subprocess
import tempfile
import unittest
from pathlib import Path


HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
UNIT = HERE / 'dispatch-recheck.service'
PLIST = HERE / 'dispatch-recheck.plist'
LABEL = 'dotfiles.dispatch-recheck'
ARGS = ['--all', '--watch', '--interval', '900']
OMARCHY = Path('/usr/share/omarchy').is_dir()
# Everything the task and script may run; the service managers are always stubs.
TOOLS = ('bash', 'env', 'dirname', 'install', 'mkdir', 'id', 'grep', 'cat', 'python3', 'python3.14', 'sleep')


class UnitFileTest(unittest.TestCase):
    def test_unit_matches_the_decided_service(self):
        unit = configparser.ConfigParser(interpolation=None, strict=True)
        unit.optionxform = str
        unit.read_string(UNIT.read_text())
        self.assertEqual('/usr/share/omarchy', unit['Unit']['ConditionPathIsDirectory'])
        self.assertEqual('simple', unit['Service']['Type'])
        self.assertEqual('on-failure', unit['Service']['Restart'])
        self.assertEqual('/usr/bin/python3 -I %h/.agents/skills/dispatch/scripts/recheck.py ' + ' '.join(ARGS),
                         unit['Service']['ExecStart'])
        self.assertEqual('default.target', unit['Install']['WantedBy'])

    def test_unit_sets_its_own_path(self):
        # The session PATH can put a mise shim for docket first; the shim fails where no Rust
        # version is active. The unit must find cargo's docket and hc without the session PATH.
        unit = configparser.ConfigParser(interpolation=None, strict=True)
        unit.optionxform = str
        unit.read_string(UNIT.read_text())
        name, _, value = unit['Service']['Environment'].partition('=')
        self.assertEqual('PATH', name)
        path = value.split(':')
        self.assertEqual(['%h/.cargo/bin', '%h/.local/bin'], path[:2])
        self.assertIn('/usr/bin', path)
        self.assertFalse(any('mise' in entry for entry in path))

    def test_unit_gives_a_pass_time_to_finish_on_stop(self):
        # Omarchy's user manager allows 2 s to stop; recheck.py finishes a pass in progress first.
        unit = configparser.ConfigParser(interpolation=None, strict=True)
        unit.optionxform = str
        unit.read_string(UNIT.read_text())
        self.assertEqual('30', unit['Service']['TimeoutStopSec'])

    @unittest.skipUnless(shutil.which('systemd-analyze'), 'systemd-analyze not installed')
    def test_systemd_accepts_the_unit(self):
        with tempfile.TemporaryDirectory() as scratch:
            copy = Path(scratch) / UNIT.name
            shutil.copyfile(UNIT, copy)
            result = subprocess.run(['systemd-analyze', '--user', 'verify', str(copy)],
                                    capture_output=True, text=True)
        self.assertEqual(0, result.returncode, result.stderr)
        self.assertNotIn(UNIT.name, result.stderr)


class PlistTemplateTest(unittest.TestCase):
    def test_template_runs_the_same_command_and_stays_up(self):
        agent = plistlib.loads(PLIST.read_bytes())
        self.assertEqual(LABEL, agent['Label'])
        self.assertIs(True, agent['KeepAlive'])
        self.assertIs(True, agent['RunAtLoad'])
        self.assertEqual(['@PYTHON@', '-I', '@HOME@/.agents/skills/dispatch/scripts/recheck.py', *ARGS],
                         agent['ProgramArguments'])
        self.assertEqual('@PATH@', agent['EnvironmentVariables']['PATH'])

    def test_tracked_files_hold_no_home_path_or_user_name(self):
        names = {getpass.getuser(), socket.gethostname().split('.')[0]}
        for path in sorted(HERE.iterdir()):
            if path.suffix in ('.service', '.plist', '.sh', '.py') and path != Path(__file__).resolve():
                text = path.read_text()
                for needle in (str(Path.home()), '/Users/', '/home/', *names):
                    self.assertNotIn(needle, text, f'{path.name} holds {needle}')

    @unittest.skipUnless(shutil.which('plutil'), 'plutil is macOS only')
    def test_plutil_accepts_the_template(self):
        subprocess.run(['plutil', '-lint', str(PLIST)], check=True, capture_output=True)


class ServiceFixture(unittest.TestCase):
    def setUp(self):
        scratch = tempfile.TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        self.root = Path(scratch.name)
        self.bin = self.root / 'bin'
        self.bin.mkdir()
        for name in TOOLS + ('task',):
            found = shutil.which(name)
            if found:
                (self.bin / name).symlink_to(found)
        self.home = self.root / 'home'
        self.home.mkdir()
        self.calls = self.root / 'calls'
        self.env = dict(PATH=str(self.bin), HOME=str(self.home), XDG_CONFIG_HOME=str(self.root / 'config'),
                        FIXTURE=str(self.root), CALLS=str(self.calls), TERM='dumb')
        self.recheck = self.home / '.agents/skills/dispatch/scripts/recheck.py'

    def stub(self, name, code):
        path = self.bin / name
        path.write_text('#!/bin/bash\nset -eu\n' + code + '\n')
        path.chmod(0o700)

    def install_recheck(self):
        self.recheck.parent.mkdir(parents=True)
        self.recheck.write_text('')

    def task(self, name):
        return subprocess.run(['task', '--dir', str(REPO), name], env=self.env, capture_output=True, text=True,
                              timeout=60)

    def doctor(self):
        return subprocess.run(['bash', str(HERE / 'service.sh'), 'doctor'], env=self.env, capture_output=True,
                              text=True, timeout=60)

    def recorded(self):
        return self.calls.read_text().splitlines() if self.calls.exists() else []


@unittest.skipUnless(OMARCHY, 'the systemd path runs only on Omarchy')
class SystemdTest(ServiceFixture):
    def setUp(self):
        super().setUp()
        self.stub('uname', 'echo Linux')
        self.stub('systemctl', '''
echo "$*" >> "$CALLS"
case $2 in
  is-active) state=$(cat "$FIXTURE/active" 2>/dev/null || echo inactive); echo "$state"; [[ $state == active ]] ;;
  is-enabled) state=$(cat "$FIXTURE/enabled" 2>/dev/null || echo disabled); echo "$state"; [[ $state == enabled ]] ;;
esac''')
        self.unit = self.root / 'config/systemd/user/dispatch-recheck.service'

    def test_install_refuses_without_recheck(self):
        result = self.task('dot:dispatch-recheck-enable')
        self.assertNotEqual(0, result.returncode)
        self.assertIn('recheck.py', result.stdout + result.stderr)
        self.assertIn('dispatch skill', result.stdout + result.stderr)
        self.assertFalse(self.unit.exists())
        self.assertEqual([], self.recorded())

    def test_install_copies_the_unit_and_enables_it(self):
        self.install_recheck()
        result = self.task('dot:dispatch-recheck-enable')
        self.assertEqual(0, result.returncode, result.stdout + result.stderr)
        self.assertEqual(UNIT.read_bytes(), self.unit.read_bytes())
        self.assertEqual(0o644, self.unit.stat().st_mode & 0o777)
        self.assertEqual(['--user daemon-reload', '--user enable dispatch-recheck.service',
                          '--user restart dispatch-recheck.service'], self.recorded())

    def test_doctor_reports_missing(self):
        result = self.doctor()
        self.assertEqual(0, result.returncode, result.stdout)
        self.assertIn('⚠️', result.stdout)
        self.assertIn('not installed', result.stdout)
        self.assertIn('task dot:dispatch-recheck-enable', result.stdout)

    def test_doctor_fails_when_installed_but_stopped(self):
        self.unit.parent.mkdir(parents=True)
        shutil.copyfile(UNIT, self.unit)
        (self.root / 'enabled').write_text('enabled')
        (self.root / 'active').write_text('failed')
        result = self.doctor()
        self.assertEqual(1, result.returncode, result.stdout)
        self.assertIn('❌', result.stdout)
        self.assertIn('failed', result.stdout)
        self.assertIn('systemctl --user status dispatch-recheck.service', result.stdout)

    def test_doctor_fails_when_installed_but_not_enabled(self):
        self.unit.parent.mkdir(parents=True)
        shutil.copyfile(UNIT, self.unit)
        (self.root / 'active').write_text('active')
        result = self.doctor()
        self.assertEqual(1, result.returncode, result.stdout)
        self.assertIn('disabled', result.stdout)

    def test_doctor_passes_when_running(self):
        self.unit.parent.mkdir(parents=True)
        shutil.copyfile(UNIT, self.unit)
        (self.root / 'enabled').write_text('enabled')
        (self.root / 'active').write_text('active')
        result = self.doctor()
        self.assertEqual(0, result.returncode, result.stdout)
        self.assertIn('✅', result.stdout)
        self.assertIn('running', result.stdout)


class LaunchdTest(ServiceFixture):
    def setUp(self):
        super().setUp()
        if not shutil.which('python3.14', path=str(self.bin)):
            self.skipTest('Python 3.14 not installed')
        self.stub('uname', 'echo Darwin')
        # Loaded and running state live in fixture files the stub flips like launchd would.
        self.stub('launchctl', '''
echo "$*" >> "$CALLS"
case $1 in
  print) [[ -f $FIXTURE/loaded ]] ;;
  bootout) /bin/rm -f "$FIXTURE/loaded" ;;
  enable) ;;
  bootstrap) : > "$FIXTURE/loaded"; : > "$FIXTURE/running" ;;
  list)
    if [[ ! -f $FIXTURE/loaded ]]; then echo 'Could not find service' >&2; exit 113; fi
    echo '{'
    if [[ -f $FIXTURE/running ]]; then echo '	"PID" = 4242;'; fi
    echo '	"LastExitStatus" = 256;'
    echo '};' ;;
esac''')
        self.agent = self.home / f'Library/LaunchAgents/{LABEL}.plist'
        self.uid = subprocess.check_output(['id', '-u'], text=True).strip()

    def test_install_refuses_without_recheck(self):
        result = self.task('dot:dispatch-recheck-enable')
        self.assertNotEqual(0, result.returncode)
        self.assertIn('recheck.py', result.stdout + result.stderr)
        self.assertFalse(self.agent.exists())
        self.assertEqual([], self.recorded())

    def test_install_renders_the_agent_and_loads_it(self):
        self.install_recheck()
        self.stub('docket', 'exit 0')
        result = self.task('dot:dispatch-recheck-enable')
        self.assertEqual(0, result.returncode, result.stdout + result.stderr)
        agent = plistlib.loads(self.agent.read_bytes())
        python = agent['ProgramArguments'][0]
        self.assertTrue(Path(python).is_absolute(), python)
        self.assertEqual(['-I', str(self.recheck), *ARGS], agent['ProgramArguments'][1:])
        self.assertIs(True, agent['KeepAlive'])
        self.assertIs(True, agent['RunAtLoad'])
        path = agent['EnvironmentVariables']['PATH'].split(':')
        for needed in ('/opt/homebrew/bin', f'{self.home}/.local/bin', f'{self.home}/.asdf/shims', str(self.bin)):
            self.assertIn(needed, path)
        self.assertNotIn('@', self.agent.read_text())
        self.assertEqual(0o644, self.agent.stat().st_mode & 0o777)
        target = f'gui/{self.uid}/{LABEL}'
        self.assertEqual([f'print {target}', f'enable {target}', f'bootstrap gui/{self.uid} {self.agent}'],
                         self.recorded())

    def rendered_path(self):
        agent = plistlib.loads(self.agent.read_bytes())
        return agent['EnvironmentVariables']['PATH'].split(':')

    def test_docket_from_a_version_manager_shim_is_not_used(self):
        # A shim that finds docket must not put its directory first; launchd would run the shim.
        shims = self.home / '.asdf/shims'
        shims.mkdir(parents=True)
        (shims / 'docket').write_text('#!/bin/bash\nexit 1\n')
        (shims / 'docket').chmod(0o700)
        self.env['PATH'] = f'{self.bin}:{shims}'
        self.install_recheck()
        result = self.task('dot:dispatch-recheck-enable')
        self.assertEqual(0, result.returncode, result.stdout + result.stderr)
        path = self.rendered_path()
        self.assertNotIn(str(shims), path[:path.index(f'{self.home}/.cargo/bin')])
        self.assertLess(path.index(f'{self.home}/.cargo/bin'), path.index(str(shims)))

    def test_plutil_rejection_stops_before_bootstrap(self):
        # Regression guard: a plist plutil rejects must never reach launchctl bootstrap.
        self.install_recheck()
        self.stub('plutil', 'echo bad plist >&2; exit 1')
        result = self.task('dot:dispatch-recheck-enable')
        self.assertNotEqual(0, result.returncode)
        self.assertFalse(any(call.startswith('bootstrap') for call in self.recorded()), self.recorded())

    def test_cargo_and_local_bin_precede_version_manager_shims(self):
        # With no docket or hc on PATH, the fixed entries still must not put a shim ahead of cargo or ~/.local.
        self.install_recheck()
        result = self.task('dot:dispatch-recheck-enable')
        self.assertEqual(0, result.returncode, result.stdout + result.stderr)
        path = self.rendered_path()
        shims = f'{self.home}/.asdf/shims'
        self.assertLess(path.index(f'{self.home}/.cargo/bin'), path.index(shims))
        self.assertLess(path.index(f'{self.home}/.local/bin'), path.index(shims))

    def test_reinstall_unloads_the_old_agent_first(self):
        self.install_recheck()
        (self.root / 'loaded').touch()
        result = self.task('dot:dispatch-recheck-enable')
        self.assertEqual(0, result.returncode, result.stdout + result.stderr)
        target = f'gui/{self.uid}/{LABEL}'
        calls = self.recorded()
        self.assertEqual([f'print {target}', f'bootout {target}', f'print {target}'], calls[:3])
        self.assertEqual(f'bootstrap gui/{self.uid} {self.agent}', calls[-1])

    def test_doctor_reports_missing(self):
        result = self.doctor()
        self.assertEqual(0, result.returncode, result.stdout)
        self.assertIn('⚠️', result.stdout)
        self.assertIn('not installed', result.stdout)

    def test_doctor_fails_when_loaded_but_stopped(self):
        self.agent.parent.mkdir(parents=True)
        self.agent.write_bytes(PLIST.read_bytes())
        (self.root / 'loaded').touch()
        result = self.doctor()
        self.assertEqual(1, result.returncode, result.stdout)
        self.assertIn('❌', result.stdout)
        self.assertIn('not running', result.stdout)

    def test_doctor_fails_when_installed_but_not_loaded(self):
        self.agent.parent.mkdir(parents=True)
        self.agent.write_bytes(PLIST.read_bytes())
        result = self.doctor()
        self.assertEqual(1, result.returncode, result.stdout)
        self.assertIn('not loaded', result.stdout)

    def test_doctor_passes_when_running(self):
        self.agent.parent.mkdir(parents=True)
        self.agent.write_bytes(PLIST.read_bytes())
        (self.root / 'loaded').touch()
        (self.root / 'running').touch()
        result = self.doctor()
        self.assertEqual(0, result.returncode, result.stdout)
        self.assertIn('✅', result.stdout)
        self.assertIn('PID 4242', result.stdout)


class WiringTest(unittest.TestCase):
    def test_doctor_runs_the_service_check(self):
        self.assertIn('services/dispatch-recheck/service.sh doctor', (REPO / 'Taskfile.dist.yml').read_text())

    def test_install_and_sync_leave_the_service_alone(self):
        text = (REPO / 'taskfiles/dotfiles.yml').read_text()
        self.assertNotIn('task: dispatch-recheck-enable', text)


if __name__ == '__main__':
    unittest.main()
