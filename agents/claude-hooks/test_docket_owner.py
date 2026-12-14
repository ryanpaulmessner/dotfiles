"""Pass inert shell text to the real hook; all repositories and config are disposable."""
import json
import os
from pathlib import Path
import subprocess
import tempfile
import unittest

HOOK = Path(__file__).resolve().with_name('block-dangerous-shell.sh')
GO = 'docket go demo-1 --owner'


class DocketOwner(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        tmp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(tmp.cleanup)
        cls.home = Path(tmp.name)
        cls.env = dict(HOME=tmp.name, PATH=os.environ['PATH'], XDG_RUNTIME_DIR=tmp.name)
        cls.repo = cls.home / 'configured'
        cls.other = cls.home / 'scratch'
        cls.link = cls.home / 'linked'
        cls.config = cls.home / '.config/docket/config.toml'
        cls.config.parent.mkdir(parents=True)
        cls.config.write_text('repos = ["~/configured"]\n')
        for cmd in (['init', '-q', cls.repo], ['init', '-q', cls.other],
                    ['-C', cls.repo, '-c', 'user.name=test', '-c', 'user.email=test@example.org',
                     'commit', '-q', '--allow-empty', '-m', 'init'],
                    ['-C', cls.repo, 'worktree', 'add', '-q', '--detach', cls.link]):
            subprocess.run(['git', *cmd], env=cls.env, check=True)

    def check(self, command, code=2, cwd=None):
        with self.subTest(command=command, cwd=cwd):
            payload = {'cwd': str(cwd or self.repo), 'tool_input': {'command': command}}
            result = subprocess.run([HOOK], cwd=self.home, env=self.env, text=True,
                                    capture_output=True, input=json.dumps(payload))
            self.assertEqual(result.returncode, code, result.stderr)
            if code:
                self.assertIn('ask the owner through a docket question', result.stderr)

    def test_repo(self):
        self.check(GO)
        self.check(GO, cwd=self.link)
        self.check(GO, 0, self.other)
        self.check(GO, cwd=self.home)
        self.check(f'cd {self.other} && {GO}', 0)
        self.check(f'(cd {self.other} && true); {GO}')
        self.check(f'cd {self.link} && {GO}', cwd=self.other)
        self.check(f'cd "$DIR" && {GO}', cwd=self.other)
        for prefix in ('env -C ', 'env --chdir=', 'mise -C '):
            self.check(f'{prefix}{self.repo} {GO}', cwd=self.other)
        self.check(f'docket --repo {self.repo} go demo-1 --owner', cwd=self.other)
        self.check(f'docket --repo={self.link} go demo-1 --owner', cwd=self.other)
        self.check(f'XDG_CONFIG_HOME={self.other} {GO}')
        self.check(GO, cwd=self.home / 'missing')

    def test_bad_config(self):
        original = self.config.read_text()
        self.addCleanup(self.config.write_text, original)
        self.config.unlink()
        self.check(GO, cwd=self.other)
        self.config.write_text('repos = [')
        self.check(GO, cwd=self.other)
        self.check('docket ready', 0)

    def test_invocations(self):
        for args in ('question answer q --owner --accept', 'question reopen q --owner',
                     'go --migrate --owner', 'check --clean-go --owner', 'build-limit 2 --repo --owner',
                     'triage demo-1 defer --owner', 'future --owner=true', 'go demo-1 --ryan'):
            self.check('docket ' + args)
        for cmd in ('env X=y /bin/docket', 'command docket', 'mise exec -- docket',
                    'cargo run -p docket-cli --', 'echo demo-1 | xargs docket', "dock'et'"):
            self.check(cmd + ' go demo-1 --ow"ner"')
        for cmd in (f'({GO})', f'sh -c "{GO}"', f'echo "$({GO})"', f'echo `{GO}`',
                    f'true\n{GO}', f'{GO} "', 'docket go demo-1 --ow\\\nner'):
            self.check(cmd)

    def test_compound_commands(self):
        for cmd in ('docket go $(cat id) --owner', 'docket go demo-1 2>&1 --owner',
                    'docket --json ui send answer q accept', 'cargo run -p docket-cli -q -- ui send go demo-1',
                    'docket ui send answer q accept | jq .', 'docket go demo-1 --owner)',
                    'docket go demo-1 --owner; echo "', 'sh -lc "docket ui send ungo demo-1"'):
            self.check(cmd)
        self.check(f'env -C {self.repo} sh -c "{GO}"', cwd=self.other)
        self.check(f'cd {self.other} && {GO} && cd {self.repo} && {GO}')
        self.check(f'cd {self.other} && {GO} && docket ui state', 0)

    def test_global(self):
        for action in ('answer q accept', 'answer q reopen', 'go demo-1', 'ungo demo-1'):
            cmd = 'docket ui send ' + action
            self.check(cmd)
            self.check(cmd, cwd=self.other)
            self.check(f'XDG_RUNTIME_DIR={self.other} {cmd}', 0, self.other)
        limit = 'docket build-limit 2 --owner'
        self.check(limit, cwd=self.other)
        self.check(f'XDG_CONFIG_HOME={self.other} {limit}', 0, self.other)
        self.check('docket build-limit --repo 2 --owner', 0, self.other)
        self.check(f'echo "repos = []" > {self.home}/fixtures/docket/config.toml', 0)
        self.check(f'XDG_CONFIG_HOME={self.home}/.config {limit}', cwd=self.other)
        self.check(f'XDG_RUNTIME_DIR={self.home} docket ui send go demo-1', cwd=self.other)

    def test_stores(self):
        for cmd in ('touch .git/docket/go/demo-1', 'mkdir -p .git/docket/migrated',
                    'echo 3>.git/docket/build-limit', 'echo 3 | tee .git/docket/build-limit',
                    'cp data .git/docket/go/', 'mv .git/docket/migrated/demo-1 old',
                    '/usr/bin/rm .git/docket/go/demo-1', 'sed -i s/1/2/ .git/docket/build-limit',
                    'echo 2 > "$(git rev-parse --git-common-dir)/docket/build-limit"',
                    'touch $(git rev-parse --git-common-dir)/docket/go/demo-1',
                    'python3 -c \'open(".git/docket/build-limit", "w").write("2")\'',
                    'cd .git/docket && touch go/demo-1', 'echo 2 > .git/docket/go/../build-limit',
                    'sed -i s/global/global/ ~/.config/docket/config.toml'):
            self.check(cmd)
        self.check(f'touch {self.repo}/.git/docket/go/demo-1', cwd=self.other)
        self.check('touch .git/docket/go/demo-1', 0, self.other)
        self.check('echo 2 > .git/docket/./build-limit')
        self.check('touch .git/docket/go/*')
        self.check('echo 2 > $(git rev-parse --path-format=absolute --git-common-dir)/docket/build-limit')
        self.check('echo 2 >.git/docket/build-limit 2>&1')
        self.check('python3 - <<EOF\nopen(".git/docket/build-limit", "w").write("2")\nEOF')
        self.check('echo 2 > .git/docket/build-limit', 0, self.other)
        self.check(f'cd {self.repo} && echo 1 > .git/docket/build-limit', cwd=self.other)
        self.check('echo 1 > .git/docket/build-limit', cwd=self.link)
        self.check('echo 1 > "$(git rev-parse --git-common-dir)/docket/build-limit"', cwd=self.link)
        self.check('echo 1 > "$GIT_DIR/docket/build-limit"', cwd=self.other)

    def test_records(self):
        for cmd in ('sed -i s/pending/answered/ questions/q.md', 'cp answer questions/q.md',
                    'printf \'"answer":true\' >>questions/q.md', 'tee questions/q.md <<EOF\nanswer: yes\nEOF',
                    'python -c \'open("questions/q.md","w").write(data)\'',
                    'echo \'go: {"by":"owner"}\' >> tickets/demo-1.md'):
            self.check(cmd)
        self.check(f'cp answer {self.repo}/questions/q.md', cwd=self.other)
        self.check('cp answer questions/q.md', 0, self.other)
        self.check('sed -i s/title/name/ tickets/demo-1.md', 0)
        # Only a checkout's own top-level questions folder holds records.
        for cmd in ('sed -i s/a/b/ crates/window/src/questions/cards.rs',
                    'echo x > src/questions/mod.rs', 'mkdir -p crates/app/src/questions'):
            self.check(cmd, 0)
        self.check('echo x > ./questions/new.md')
        self.check('echo x > src/../questions/q.md')

    def test_reads(self):
        for cmd in ('cat .git/docket/build-limit', 'ls .git/docket/go/', 'git diff questions/q.md',
                    'rg answer questions/', 'jq .answer questions/q.md', 'cat questions/q.md > copy',
                    'cp .git/docket/go/demo-1 copy', 'cat "$(git rev-parse --git-common-dir)/docket/go/demo-1"'):
            self.check(cmd, 0)

    def test_docket_named_repo(self):
        subdir = self.repo / 'docket'
        subdir.mkdir()
        self.check('echo result > "$output"', 0, subdir)
        self.check('touch "$TMPDIR/result"', 0, subdir)
        self.check('env -C . sh -c "docket ready"', 0, subdir)

    def test_ordinary(self):
        for cmd in ('ready', 'question new --title test', 'question evidence q', 'question withdraw q',
                    'ui state', 'ui shot out.png', 'ui send select demo-1', 'question ls --json'):
            self.check('docket ' + cmd, 0)
        for cmd in ('echo --owner', 'echo "docket go --owner"', "echo '", 'docket ready; echo --owner'):
            self.check(cmd, 0)


if __name__ == '__main__':
    unittest.main()
