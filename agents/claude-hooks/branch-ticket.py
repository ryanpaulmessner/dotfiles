#!/usr/bin/env python3
"""Refuse `git push` of a branch whose name carries no ticket id, in repos that use docket.

Reads the hook payload on stdin. Exit 1 with a reason on stdout to block. Fails open: when the
repository cannot be worked out from the command text, the push is allowed.
"""
import json
import os
import re
import shlex
import subprocess
import sys

EXEMPT = {'pr-assets'}


def prefix_for(directory):
    try:
        top = subprocess.check_output(['git', '-C', directory, 'rev-parse', '--show-toplevel'],
                                      stdin=subprocess.DEVNULL, stderr=subprocess.DEVNULL, text=True).strip()
        with open(os.path.join(top, 'docket.toml'), encoding='utf-8') as handle:
            found = re.search(r'^prefix\s*=\s*"([a-z0-9]+)"', handle.read(), re.M)
    except (OSError, subprocess.CalledProcessError):
        return None
    return found.group(1) if found else None


def expand(path, cwd):
    path = os.path.expanduser(path.replace('$HOME', '~', 1) if path.startswith('$HOME') else path)
    if '$' in path or '`' in path:
        return None
    return os.path.realpath(os.path.join(cwd, path))


def check(command, cwd):
    lexer = shlex.shlex(command.replace('\\\n', ''), posix=True, punctuation_chars=';&|()\n')
    lexer.whitespace = ' \t\r'
    lexer.whitespace_split = True
    lexer.commenters = ''
    segment = []
    for token in [*lexer, ';']:
        if not re.fullmatch(r'[;&|()\n]+', token):
            segment.append(token)
            continue
        words, segment = segment, []
        if len(words) == 2 and words[0] == 'cd':
            cwd = expand(words[1], cwd) if cwd else None
            continue
        if 'git' not in words or 'push' not in words:
            continue
        directory = cwd
        rest = words[words.index('git') + 1:]
        if rest[:1] == ['-C'] and len(rest) > 1:
            directory = expand(rest[1], cwd) if cwd else None
        if not directory:
            continue
        refspec = next((w for w in reversed(rest) if ':' in w), None)
        if not refspec:
            continue
        branch = refspec.split(':', 1)[1]
        prefix = prefix_for(directory)
        if not prefix or branch in EXEMPT:
            continue
        if not re.search(rf'(^|[/_.-]){re.escape(prefix)}-[a-z0-9]+', branch):
            raise ValueError(f'branch "{branch}" names no ticket. This repo uses docket: put the ticket id in '
                             f'the branch name, for example docs/{prefix}-abc-short-name, so the pull request '
                             f'is tied to its ticket.')


def main():
    payload = json.load(sys.stdin)
    tool = payload.get('tool_input') or {}
    try:
        check(tool.get('command') or tool.get('cmd') or '', payload.get('cwd') or os.getcwd())
    except ValueError as error:
        print(error)
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(main())
