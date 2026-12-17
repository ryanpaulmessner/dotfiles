import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path


SCRIPT = Path(__file__).with_name('first-run.sh').resolve()


class EntryPointTest(unittest.TestCase):
    def test_guide_is_tracked_as_executable(self):
        # With core.fileMode=false a local chmod can hide a broken checkout.
        entry = subprocess.check_output(
            ['git', 'ls-files', '-s', '--error-unmatch', '--', 'backup/first-run.sh'],
            cwd=SCRIPT.parents[1], text=True)
        self.assertEqual('100755', entry.split()[0], 'Run git update-index --chmod=+x backup/first-run.sh')


class FirstRunTest(unittest.TestCase):
    def setUp(self):
        scratch = tempfile.TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        self.root = Path(scratch.name)
        self.bin = self.root / 'bin'
        self.bin.mkdir()
        for name in ('bash', 'python3', 'rsync', 'dirname'):
            (self.bin / name).symlink_to(shutil.which(name))
        self.home = self.root / 'home'
        self.home.mkdir()
        self.env = dict(PATH=str(self.bin), HOME=str(self.home), XDG_CONFIG_HOME=str(self.home / 'config'),
                        XDG_STATE_HOME=str(self.root / 'state'), FIXTURE=str(self.root))
        self.stub('systemd-ask-password', 'echo fake-only')
        self.stub('omarchy-notification-send', 'exit 1')
        self.stub('findmnt', '''
if [[ $1 == -J ]]; then
    path=${!#}
    printf '{"filesystems":[{"size":"4T","label":"%s"}]}' "${path##*/}"
else
    exec 3<"${!#}"
    while read -r key value; do
        if [[ $key == mnt_id: ]]; then echo "$value ${!#}"; exit; fi
    done < /proc/self/fdinfo/3
fi''')
        self.stub('systemctl', '''
if [[ $2 == list-timers ]]; then echo 'Next 03:30'; exit; fi
[[ -f $FIXTURE/enabled ]]''')
        self.stub('task', '[[ $1 == dot:backup-enable ]] && : > "$FIXTURE/enabled"')
        self.config = self.home / 'config/routine-backup/config.toml'
        self.config.parent.mkdir(parents=True, mode=0o700)
        self.password = self.config.parent / 'secret'
        (self.home / 'cipher').mkdir()
        (self.home / 'cipher/gocryptfs.conf').touch()
        self.one = self.root / 'one'
        self.two = self.root / 'two'
        text = f'''cipher = "{self.home}/cipher"
unlocked = "{self.home}/locked"
password_file = "{self.password}"
exclude = ["cache"]
'''
        for name in ('library', 'one', 'two'):
            path = self.root / name
            path.mkdir()
            text += ('[media]' if name == 'library' else '[[drives]]') + '\n'
            text += f'path = "{path}"\nuuid = "{path}"\nreserve_bytes = 0\n'
        self.config.write_text(text)
        self.config.chmod(0o600)

    def stub(self, name, code):
        path = self.bin / name
        path.write_text('#!/bin/bash\nset -eu\n' + code + '\n')
        path.chmod(0o700)

    def install(self):
        self.stub('restic', '''
case " $* " in
    *' version '*) echo 'restic fixture' ;;
    *' init '*) echo "$PWD" > home-restic/config ;;
    *' backup '*)
        for dir in "$HOME"/denied-*; do
            if [[ -d $dir && ! -r $dir ]]; then
                printf '{"message_type":"error","item":"%s"}\\n' "$dir" >&2
                printf '{"message_type":"error","item":"%s"}\\n' "$dir"
                failed=1
            fi
        done
        if [[ ${failed:-} ]]; then exit 3; fi
        if [[ $* != *--dry-run* ]]; then
            echo applied >> "$FIXTURE/actions"
            for file in "$HOME"/.routine-backup-test-*; do
                printf '%s\\n' "$(<"$file")" > "home-restic/${file##*/}"
            done
        fi
        echo '{"message_type":"summary","files_new":1,"files_changed":0,"data_added":12,"snapshot_id":"abc"}' ;;
    *' snapshots '*) echo '[]' ;;
    *' check '*) echo '{"message_type":"summary","num_errors":0}' ;;
    *' dump '*)
        file=${!#}
        if [[ $PWD == */two && -f $FIXTURE/bad ]]; then echo mismatch; else printf '%s\\n' "$(<"home-restic/${file##*/}")"; fi ;;
    *) exit 1 ;;
esac''')

    def guide(self, answers='', status=0):
        result = subprocess.run([SCRIPT], input=answers.replace(' ', '\n') + '\n', text=True,
                                env=self.env, capture_output=True, timeout=15)
        output = result.stdout + result.stderr
        self.assertEqual(status, result.returncode, output)
        self.assertNotIn('fake-only', output)
        return output

    def test_placeholder_needs_consent_and_saves_only_password_file(self):
        self.install()
        placeholder = '<private-passphrase-file>'
        original = self.config.read_text().replace(str(self.password), placeholder) + '# keep this comment\n'
        self.config.write_text(original)
        paused = self.guide('y n')
        self.assertIn('password_file', paused)
        self.assertIn('passphrase', paused)
        self.assertNotIn(placeholder, paused)
        self.assertEqual(original, self.config.read_text())
        out = self.guide('y y 1 y y n')
        default = self.config.parent / 'passphrase'
        self.assertNotIn(str(default), out)
        self.assertTrue(default.is_file())
        self.assertEqual(original.replace(placeholder, str(default)), self.config.read_text())
        self.assertEqual(0o600, self.config.stat().st_mode & 0o777)
        self.assertIn('Resuming your saved setup', self.guide('y n'))

    def test_bad_paths_name_the_setting_not_the_value(self):
        self.install()
        original = self.config.read_text()
        for key in ('unlocked', 'cipher', 'password_file'):
            for value in ('"/outside/private-name"', '"<private-name>"', '42', None):
                if key == 'password_file' and value == '"<private-name>"':
                    continue
                with self.subTest(key=key, value=value):
                    lines = [line for line in original.splitlines() if not line.startswith(key + ' =')]
                    if value:
                        lines.insert(0, f'{key} = {value}')
                    self.config.write_text('\n'.join(lines))
                    out = self.guide('y', 1)
                    self.assertIn(key, out)
                    self.assertIn('absolute', out)
                    self.assertIn('home', out)
                    self.assertNotIn('private-name', out)
        self.assertFalse(self.password.exists())

    def test_bad_password_permissions_do_not_print_filename(self):
        self.install()
        self.password.touch(mode=0o600)
        self.password.chmod(0o644)
        out = self.guide('y 1', 1)
        self.assertIn('password_file', out)
        self.assertIn('0600', out)
        self.assertNotIn(self.password.name, out)

    def test_password_file_parent_is_not_a_directory(self):
        self.install()
        self.password.touch()
        self.config.write_text(self.config.read_text().replace(str(self.password), str(self.password / 'hidden')))
        out = self.guide('y 1 y', 1)
        self.assertIn('password_file', out)
        self.assertIn('0700', out)
        self.assertNotIn('hidden', out)

    def test_default_requires_private_settings_folder(self):
        self.install()
        original = self.config.read_text().replace(str(self.password), '<placeholder>')
        self.config.write_text(original)
        self.config.parent.chmod(0o755)
        out = self.guide('y y', 1)
        self.assertIn('0700', out)
        self.assertEqual(original, self.config.read_text())

    def test_preview_lists_unreadable_items_only_in_guide(self):
        self.install()
        for i in range(6):
            denied = self.home / f'denied-{i}'
            denied.mkdir(mode=0)
            self.addCleanup(denied.chmod, 0o700)
        out = self.guide('y 1 y y y y', 1)
        for i in range(5):
            self.assertEqual(1, out.count(str(self.home / f'denied-{i}')), out)
        self.assertNotIn('denied-5', out)
        self.assertIn('sudo', out)
        self.assertIn('exclude', out)
        self.assertIn('Preview incomplete', out)
        log, = (self.root / 'state').rglob('*.log')
        self.assertNotIn('denied-', log.read_text())
        self.assertEqual(2, log.read_text().count('unreadable=12'))
        self.assertFalse((self.root / 'actions').exists())

    def test_resume_each_write_and_restore_gate(self):
        self.install()
        self.guide('y 1 y n')
        self.assertEqual(0o600, self.password.stat().st_mode & 0o777)
        self.assertEqual([], list(self.one.iterdir()))
        self.guide('y 1 y n')
        self.assertTrue((self.one / '.routine-backup').is_file())
        self.assertEqual([], list(self.two.iterdir()))
        preview = self.guide('y y y no')
        self.assertIn('Media space after reserve', preview)
        self.assertFalse((self.root / 'actions').exists())
        (self.root / 'bad').touch()
        failed = self.guide('y y y y y y', 1)
        self.assertIn('Restore mismatch', failed)
        self.assertFalse((self.root / 'enabled').exists())
        (self.root / 'bad').unlink()
        out = self.guide('y y n')
        self.assertIn('Drive 1: full check and restore already passed', out)
        self.assertFalse((self.root / 'enabled').exists())
        out = self.guide('y yes')
        self.assertIn('Next 03:30', out)
        self.assertIn('timer enabled and active', self.guide('y'))
        self.assertEqual(['applied', 'applied'], (self.root / 'actions').read_text().splitlines())

    def test_stale_restore_cannot_enable_timer(self):
        self.install()
        self.guide('y 2 y y y y y y y n')
        receipt, = (self.root / 'state').rglob('backup')
        receipt.unlink()
        self.assertIn('Inconsistent setup', self.guide('y y y y', 1))
        self.assertFalse((self.root / 'enabled').exists())

    def test_missing_drive_stops_before_writes(self):
        self.install()
        self.two.rmdir()
        self.assertIn('connect the configured drive', self.guide('y 1 y', 1))
        self.assertFalse(self.password.exists())
        self.assertEqual([], list(self.one.iterdir()))

    def test_failed_password_prompt_publishes_nothing(self):
        self.install()
        self.stub('systemd-ask-password', 'echo fake-only; exit 1')
        self.assertIn('systemd-ask-password failed', self.guide('y 1 y', 1))
        self.assertEqual([self.config], list(self.config.parent.iterdir()))

    def test_refuse_unrecognized_destinations(self):
        self.install()
        marker = self.two / '.routine-backup'
        marker.write_text('existing')
        self.assertIn('Existing marker', self.guide('yes 2 y y', 1))
        self.assertFalse(self.password.exists())
        self.assertEqual('existing', marker.read_text())
        marker.unlink()
        (self.two / 'home-restic').symlink_to('missing')
        self.assertIn('Existing marker', self.guide('yes 2 y', 1))
        self.assertFalse(marker.exists())

    def test_prerequisites_and_consent(self):
        out = self.guide(status=1)
        self.assertEqual(1, out.count('sudo pacman -S restic'))
        self.assertNotIn('config.toml', out)
        self.install()
        self.guide('no')
        self.guide('yes 1 yesterday')
        self.assertFalse(self.password.exists())
        self.assertFalse((self.root / 'state').exists())
        self.assertEqual([], list(self.one.iterdir()))
        self.config.unlink()
        self.assertIn('config.toml', self.guide('yes', 1))
