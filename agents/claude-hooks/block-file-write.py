"""Check Claude file mutations as literal writes, never as shell commands."""
import json
from pathlib import Path
import runpy
import subprocess
import sys


def check(payload):
    owner = runpy.run_path(str(Path(__file__).with_name('docket-owner.py')))
    cwd = Path(payload['cwd'])
    tool = payload['tool_input']
    if payload['tool_name'] == 'NotebookEdit' and 'notebook_path' in tool:
        raw = tool['notebook_path']
    else:
        raw = tool['file_path']
    if not raw or not cwd.is_absolute():
        raise ValueError
    path = cwd / Path(raw).expanduser()
    try:
        owner['file_write'](path, cwd)
    except (owner['ApprovalWrite'], owner['QueryFailure'], owner['BuildEdit']) as error:
        print(f'BLOCKED: {error}', file=sys.stderr)
        sys.exit(2)


if __name__ == '__main__':
    try:
        check(json.load(sys.stdin))
    except (KeyError, ValueError, TypeError, RuntimeError, OSError, subprocess.SubprocessError):
        print('BLOCKED: Owner action or unclear target: ask the owner through a docket question.',
              file=sys.stderr)
        sys.exit(2)
