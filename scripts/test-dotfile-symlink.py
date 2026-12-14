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
    shutil.copy(root / 'scripts/config-files.sh', repo / 'scripts')
    for tool in ('tmux', 'ghostty', 'herdr-app'):
        shutil.copytree(root / 'config' / tool, repo / 'config' / tool)
    subprocess.run(['git', 'init', '-q'], cwd=repo, check=True)
    subprocess.run(['git', 'add', 'config/herdr-app'], cwd=repo, check=True)
    (home / '.config').mkdir()

    # No repo aliases file: even a dangling replacement link loses user data.
    local = home / '.aliases'
    local.write_text('keep this')
    for name in ('gitignore', 'gitmessage', 'ignore'):
        (repo / name).write_text('managed')
    (home / '.gitignore').write_text('old file')
    (home / '.gitmessage').symlink_to(repo / 'gitmessage')
    (home / '.ignore').symlink_to(local)

    subprocess.run(
        ['task', '--silent', 'dot:symlink'], cwd=repo, check=True,
        env={'HOME': str(home), 'PATH': os.environ['PATH']}, stdout=subprocess.DEVNULL,
    )
    assert not local.is_symlink() and local.read_text() == 'keep this', 'lost local .aliases'
    assert not os.path.lexists(home / '.ctags'), 'linked a missing source'
    for name in ('gitignore', 'gitmessage', 'ignore'):
        target = home / f'.{name}'
        assert target.is_symlink() and target.samefile(repo / name), target
    print('PASS: missing sources, real home file, correct link, wrong link')
