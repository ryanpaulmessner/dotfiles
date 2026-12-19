#!/usr/bin/env python3
"""Fail when staged lines add an absolute home path (a user's /home/<name>/ or /Users/<name>/).

Only added lines are checked, so a commit that rewrites an old hit to ~ passes.
Run from the repo root. Exit 0 clean, 1 findings, 2 git failed.

Why a script, not a gitleaks rule: `task ci:run` runs at commit-msg, and gitleaks only
scans staged files or full history. A history scan would need every past hit baselined.
"""

import re
import subprocess
import sys

# Lowercase names only, as in the rewrite. A path with home nested under another directory
# (under a tmp dir) is not an absolute home path. linuxbrew and Shared are system prefixes.
HOME_PATH = re.compile(r"(?<![A-Za-z0-9._~/-])/(?:home|Users)/(?!(?:linuxbrew|Shared)/)[a-z][a-z0-9_-]*/")


def added_lines():
    """Yield (path, line number, text) for each line the index adds over HEAD."""
    diff = subprocess.run(
        ["git", "diff", "--cached", "--no-color", "--no-ext-diff", "-U0", "--diff-filter=AM",
         "--src-prefix=a/", "--dst-prefix=b/"],
        capture_output=True,
        text=True,
    )
    if diff.returncode != 0:
        sys.stderr.write(diff.stderr)
        sys.exit(2)
    path, lineno, in_hunk = None, 0, False
    for line in diff.stdout.splitlines():
        if line.startswith("diff --git "):
            path, in_hunk = None, False
        elif not in_hunk and line.startswith("+++ "):
            path = line[len("+++ b/"):] if line.startswith("+++ b/") else None
        elif line.startswith("@@"):
            in_hunk = True
            lineno = int(re.search(r"\+(\d+)", line).group(1))
        elif in_hunk and line.startswith("+") and path is not None:
            yield path, lineno, line[1:]
            lineno += 1


def main():
    findings = [
        (path, n, text.strip())
        for path, n, text in added_lines()
        if HOME_PATH.search(text)
    ]
    for path, n, text in findings:
        print(f"{path}:{n}: absolute home path (use ~/ instead): {text}", file=sys.stderr)
    return 1 if findings else 0


if __name__ == "__main__":
    sys.exit(main())
