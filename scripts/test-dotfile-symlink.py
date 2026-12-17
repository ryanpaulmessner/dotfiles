"""Exercise dot:symlink against a disposable repo and HOME, never the live checkout."""

import os
from pathlib import Path
import shutil
import subprocess
import tempfile


root = Path(__file__).resolve().parents[1]
with tempfile.TemporaryDirectory() as tmp:
    home = Path(tmp).resolve()
    repo = home / 'dotfiles'
    shutil.copytree(root / 'taskfiles', repo / 'taskfiles')
    shutil.copy(root / 'Taskfile.dist.yml', repo)
    (repo / 'agents/claude-hooks').mkdir(parents=True)
    (repo / 'config/example').mkdir(parents=True)
    (repo / 'scripts').mkdir()
    for script in ('config-files.sh', 'coordinator-link.sh'):
        shutil.copy(root / 'scripts' / script, repo / 'scripts')
    for tool in ('tmux', 'ghostty', 'herdr-app'):
        shutil.copytree(root / 'config' / tool, repo / 'config' / tool)
    env = {key: value for key, value in os.environ.items() if not key.startswith('GIT_')}
    subprocess.run(['git', 'init', '-q'], cwd=repo, env=env, check=True)
    subprocess.run(['git', 'add', 'config/herdr-app'], cwd=repo, env=env, check=True)
    (home / '.config').mkdir()

    # No repo aliases file: even a dangling replacement link loses user data.
    local = home / '.aliases'
    local.write_text('keep this')
    for name in ('gitignore', 'gitmessage', 'ignore'):
        (repo / name).write_text('managed')
    (home / '.gitignore').write_text('old file')
    (home / '.gitmessage').symlink_to(repo / 'gitmessage')
    (home / '.ignore').symlink_to(local)

    bin_dir = home / '.local/bin'
    command = bin_dir / 'coordinator-start'
    env = {'HOME': str(home), 'PATH': f"{bin_dir}:{os.environ['PATH']}"}

    def symlink():
        subprocess.run(['task', '--silent', 'dot:symlink'], cwd=repo, check=True, env=env,
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    def check_launcher():
        # A launcher elsewhere on the developer's PATH must not satisfy the check.
        return subprocess.run(['bash', 'scripts/coordinator-link.sh', 'check'], cwd=repo,
                              env={**env, 'PATH': f'{bin_dir}:/usr/bin:/bin'}, stdout=subprocess.DEVNULL).returncode

    symlink()
    assert not os.path.lexists(command), 'linked a launcher that is not installed'
    assert check_launcher() == 0, 'a machine without the skill must not fail doctor'

    launcher = home / '.claude/skills/dispatch/scripts/coordinator-start'
    launcher.parent.mkdir(parents=True)
    launcher.write_text('#!/bin/sh\n')
    launcher.chmod(0o755)
    assert check_launcher() == 1, 'missed an absent link'
    older = home / 'older'
    older.write_text('#!/bin/sh\n')
    older.chmod(0o755)
    bin_dir.mkdir(parents=True)
    command.symlink_to(older)
    assert check_launcher() == 1, 'missed a link to another copy'
    symlink()
    assert os.readlink(command) == str(launcher), 'link must go through the installed skill'
    assert check_launcher() == 0
    command.unlink()
    command.write_text('keep this')
    symlink()
    assert command.read_text() == 'keep this', 'replaced a real file'

    assert not local.is_symlink() and local.read_text() == 'keep this', 'lost local .aliases'
    assert not os.path.lexists(home / '.ctags'), 'linked a missing source'
    for name in ('gitignore', 'gitmessage', 'ignore'):
        target = home / f'.{name}'
        assert target.is_symlink() and target.samefile(repo / name), target
    if not Path('/usr/share/omarchy').is_dir():
        mac = home / '.config/ghostty/mac.conf'
        assert mac.is_symlink() and mac.samefile(repo / 'config/ghostty/mac.conf')
    print('PASS: missing sources, real home file, correct link, wrong link, launcher')
