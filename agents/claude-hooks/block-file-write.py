"""Check Claude file mutations as literal writes, never as shell commands."""
import json
from pathlib import Path
import runpy
import subprocess
import sys


def check(payload):
    file_write = runpy.run_path(str(Path(__file__).with_name('docket-owner.py')))['file_write']
    cwd = Path(payload['cwd'])
    tool = payload['tool_input']
    if payload['tool_name'] == 'NotebookEdit' and 'notebook_path' in tool:
        raw = tool['notebook_path']
    else:
        raw = tool['file_path']
    if not raw or not cwd.is_absolute():
        raise ValueError
    path = cwd / Path(raw).expanduser()
    file_write(path, cwd)


if __name__ == '__main__':
    try:
        check(json.load(sys.stdin))
    except (KeyError, ValueError, TypeError, RuntimeError, OSError, subprocess.SubprocessError):
        print('BLOCKED: Owner action or unclear target: ask the owner through a docket question.',
              file=sys.stderr)
        sys.exit(2)
