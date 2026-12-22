from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest


CHECK = Path(__file__).resolve().with_name('herdr-contract.sh')
BASH = shutil.which('bash')


class HerdrContractTest(unittest.TestCase):
    def setUp(self):
        self.sandbox = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.bin = self.sandbox / 'bin'
        self.bin.mkdir()
        (self.bin / 'python3').symlink_to(sys.executable)
        (self.bin / 'hc').symlink_to(shutil.which('false'))
        self.skills = self.sandbox / 'skills checkout'
        self.contract = self.skills / 'skills/dispatch/scripts/hc-contract.py'
        self.contract.parent.mkdir(parents=True)

    def run_check(self):
        return subprocess.run(
            [BASH, str(CHECK)],
            cwd=self.sandbox,
            env={'HOME': str(self.sandbox), 'PATH': str(self.bin), 'SKILLS_DIR': str(self.skills)},
            capture_output=True,
            text=True,
            timeout=5,
        )

    def test_passing_contract_prints_script_output(self):
        self.contract.write_text('print("hc contract passed")\n')
        result = self.run_check()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout, '  ✅ Herdr contract: hc contract passed\n')

    def test_failing_contract_returns_failure_with_script_output(self):
        self.contract.write_text('raise SystemExit("hc wait: expected a timeout on the live terminal")\n')
        result = self.run_check()
        self.assertEqual(result.returncode, 1, result.stdout)
        self.assertEqual(result.stdout, '  ❌ Herdr contract: hc wait: expected a timeout on the live terminal\n')

    def test_missing_script_prints_one_skip_naming_skills_checkout(self):
        result = self.run_check()
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertEqual(
            result.stdout,
            f'  ⏭️  Herdr contract: missing check script in skills checkout {self.skills} (set SKILLS_DIR)\n',
        )
        self.assertEqual(result.stderr, '')

    def test_default_checkout_falls_back_to_dev_skills(self):
        def run():
            return subprocess.run([BASH, str(CHECK)], cwd=self.sandbox, capture_output=True, text=True, timeout=5,
                                  env={'HOME': str(self.sandbox), 'PATH': str(self.bin)}).stdout
        for name in ('dev/skills', 'dev/utils/skills'):  # The Omarchy location wins once it exists.
            contract = self.sandbox / name / 'skills/dispatch/scripts/hc-contract.py'
            contract.parent.mkdir(parents=True)
            contract.write_text(f'print({name!r})\n')
            self.assertEqual(run(), f'  ✅ Herdr contract: {name}\n')

    def test_missing_hc_skips_without_running_script(self):
        (self.bin / 'hc').unlink()
        self.contract.write_text('from pathlib import Path\nPath("ran-contract").touch()\n')
        result = self.run_check()
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertEqual(result.stdout, '  ⏭️  Herdr contract: hc is not on PATH\n')
        self.assertFalse((self.sandbox / 'ran-contract').exists())


if __name__ == '__main__':
    unittest.main()
