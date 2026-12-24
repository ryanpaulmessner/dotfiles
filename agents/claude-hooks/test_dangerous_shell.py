#!/usr/bin/env python3
"""Cases for block-dangerous-shell.sh, run through the real hook."""

import json
import os
from pathlib import Path
import re
import shlex
import shutil
import subprocess
import tempfile
import time
import unittest

from test_docket_owner import stub_paths

HOOK = os.path.join(os.path.dirname(os.path.abspath(__file__)), "block-dangerous-shell.sh")


def setUpModule():
    if not shutil.which('shfmt'):
        raise unittest.SkipTest('shell guard tests require shfmt')
    tmp = tempfile.TemporaryDirectory()
    unittest.addModuleCleanup(tmp.cleanup)
    env = dict(HOME=tmp.name, PATH=os.environ['PATH'], XDG_RUNTIME_DIR=tmp.name,
               XDG_CONFIG_HOME=tmp.name + '/.config', XDG_DATA_HOME=tmp.name + '/.local/share',
               MISE_DATA_DIR=os.getenv('MISE_DATA_DIR', str(Path.home() / '.local/share/mise')),
               ASDF_DATA_DIR=os.getenv('ASDF_DATA_DIR', str(Path.home() / '.asdf')))
    stub_paths(Path(tmp.name), env)
    HOOK_ENV.update(env)


HOOK_ENV = {}


def invoke(command, *, cwd=None, env=None):
    payload = json.dumps({"cwd": str(cwd or os.path.expanduser("~")), "tool_input": {"command": command}})
    return subprocess.run(["bash", HOOK], input=payload, env=env or HOOK_ENV, text=True, capture_output=True)


def run(command):
    return invoke(command).returncode


def isolated_tool_path(directory):
    for tool in ('bash', 'dirname', 'cat', 'jq', 'grep', 'git', 'python3.14', 'python3'):
        if src := shutil.which(tool):
            Path(directory, tool).symlink_to(src)
    return dict(HOOK_ENV, PATH=directory)


class QuotedSearchPatterns(unittest.TestCase):
    def test_backticks_after_angle_brackets_are_literal_pattern_text(self):
        for command in (
            "rg -n 'archives `archive/<branch>`'",
            "rg -n 'literal `<` in a pattern'",
            """rg -n 'then `python3 "$D/launch.py" go <ticket>`'""",
            r'''rg -n -o 'open or answered|same command after a pick|refuses a dirty worktree or a live prototype terminal|archives the local branch as `archive/<branch>`|then `python3 "\$D/launch.py" go <ticket> --name <name> --branch <branch> --from <fills file>`' skills/dispatch/closeout.md skills/dispatch/launch.md''',
        ):
            with self.subTest(command=command):
                result = invoke(command)
                self.assertEqual(result.returncode, 0, result.stderr)


class InlinePythonRecords(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        checkout = tempfile.TemporaryDirectory(dir=HOOK_ENV['HOME'])
        cls.addClassCleanup(checkout.cleanup)
        cls.repo = Path(checkout.name)
        subprocess.run(['git', 'init', '-q', cls.repo], env=HOOK_ENV, check=True)
        for name in ('questions', 'steps'):
            (cls.repo / name).mkdir()

    def check_script(self, source, *, prefix='', suffix='', code=0):
        self.check_command(f'{prefix}python3 -c {shlex.quote(source)}{suffix}', code=code)

    def check_command(self, command, *, code):
        payload = {'hook_event_name': 'PreToolUse', 'tool_name': 'Bash',
                   'cwd': str(self.repo), 'tool_input': {'command': command}}
        result = subprocess.run(['bash', HOOK], input=json.dumps(payload), env=HOOK_ENV,
                                text=True, capture_output=True)
        self.assertEqual(result.returncode, code, result.stderr)
        if code:
            self.assertIn('BLOCKED:', result.stderr)

    def test_inline_dict_lookup(self):
        self.check_script('d={};d.get("questions",[])')

    def test_filter_docket_json(self):
        self.check_script('''
import json, sys
rows = json.load(sys.stdin)
rows = rows if isinstance(rows, list) else rows.get("questions", [])
[print(row.get("title")) for row in rows if row.get("state") == "open"]
''', prefix='docket question ls --json 2>/dev/null | ')

    def test_filter_scratch_json(self):
        with tempfile.TemporaryDirectory() as scratch:
            data = Path(scratch) / 'questions.json'
            data.write_text('{"questions": []}')
            self.check_script(f'''
import json
path = {str(data)!r}
rows = json.load(open(path))
rows = rows if isinstance(rows, list) else rows.get("questions", [])
[print({{key: row.get(key) for key in ("state", "title")}}) for row in rows]
''')

    def test_writes_or_unclear_actions_stay_refused(self):
        for source in ('open("questions/q.md", "w")',
                       'Path("steps/x").write_text("y")',
                       'os.remove("questions/q.md")',
                       'open("questions/q.md", mode)',
                       'd={}; d.get("questions", []); open(dest, mode)',
                       'd={}; d.get("questions", []); exec("pass")',
                       'd={}; d.get("steps", []); eval("1")',
                       'reader.get("questions", [])'):
            with self.subTest(source=source):
                self.check_script(source, code=2)

    def test_read_only_script_does_not_exempt_shell_redirect(self):
        self.check_script('d={};print(d.get("questions",[]))', suffix=' > steps/x', code=2)

    def test_backtick_substitution_does_not_exempt_record_write(self):
        self.check_command('echo `printf text > steps/x`', code=2)

    def test_backtick_substitution_in_redirect_target_is_checked(self):
        self.check_command('printf text >`touch steps/x`', code=2)


class RemoteSteps(unittest.TestCase):
    blocked = ("docket step create 'Apply links and check launcher' --machine work_mac "
               "--action 'Apply and check' --run 'cd ~/dev/skills-worktrees/adopt-upstream && "
               "python3 scripts/link.py --apply | tail -1 && ls -l ~/.claude/skills/dispatch/scripts/coordinator-start "
               "&& python3 ~/.claude/skills/dispatch/scripts/coordinator-start --help | head -1' "
               "--expect 'Launcher usage' --then 'Resume trial'")
    allowed = ("docket step create 'Apply links' --machine work_mac --action 'Apply links from the checkout' "
               "--run 'python3 scripts/link.py --apply' --expect 'Links applied' --then 'Check launcher'")
    ask = 'python3 ~/.claude/skills/dispatch/scripts/ask.py step demo-1'

    def assertRefused(self, command):
        result = invoke(command)
        self.assertEqual(result.returncode, 2)
        self.assertEqual(result.stderr, 'BLOCKED: Use one short tracked command on that machine, or ticket it first.\n'
                         f'Command: {command}\n')

    def test_fixtures(self):
        self.assertRefused(self.blocked)
        self.assertEqual(run(self.allowed), 0)

    def test_machine_required(self):
        self.assertRefused(self.blocked)
        self.assertEqual(run(self.blocked.replace(' --machine work_mac', '')), 0)

    def test_length(self):
        for size in (150, 61, 60):
            with self.subTest(size=size):
                command = self.allowed.replace('python3 scripts/link.py --apply', 'x' * size)
                if size > 60:
                    self.assertRefused(command)
                else:
                    self.assertEqual(run(command), 0)

    def test_and(self):
        self.assertRefused(self.allowed.replace('python3 scripts/link.py --apply', 'a && b'))

    def test_pipe(self):
        self.assertRefused(self.allowed.replace('python3 scripts/link.py --apply', 'a|b'))

    def test_semicolon(self):
        self.assertRefused(self.allowed.replace('python3 scripts/link.py --apply', 'a;b'))

    def test_flags_after_actions(self):
        for flags in ("--run='a;b' --machine work_mac", "--run 'a;b' --machine=work_mac",
                      "--run='a;b' --machine=work_mac"):
            with self.subTest(flags=flags):
                self.assertRefused(f'docket step create Check --action Check {flags} --expect ok --then Done')

    def test_every_action(self):
        self.assertRefused(self.allowed + " --action Check --run 'a;b' --expect ok --action End --run ls --expect ok")

    def test_ask(self):
        self.assertRefused(self.blocked.replace('docket step create', self.ask))
        self.assertEqual(run(self.allowed.replace('docket step create', self.ask)), 0)

    def test_ask_options(self):
        command = self.blocked.replace('docket step create', self.ask)
        for variant in (command.replace('--machine', '--json --machine'),
                        command.replace('python3 ~/', 'python3 -E ~/', 1)):
            with self.subTest(variant=variant):
                self.assertRefused(variant)

    def test_quoted_data(self):
        self.assertRefused(self.blocked)
        for prefix in ('echo', 'docket note demo-1'):
            with self.subTest(prefix=prefix):
                self.assertEqual(run(f'{prefix} "{self.blocked}"'), 0)

    def test_literal_values(self):
        for flags in ("--machine=lab --run='~/dev'", "--machine lab --copy 'a;b'",
                      "--note '--machine=lab' --run 'a;b'", '--run "$cmd"', "--machine lab --note '--run=a;b'"):
            with self.subTest(flags=flags):
                self.assertEqual(run(f'docket step create Check {flags} --then Done'), 0)

    def test_nonliteral(self):
        for flags in ('--machine "$target" --run ls', '--machine=lab --run="$(cmd)"',
                      '--machine=$(target) --run ls', '--machine lab --run "$cmd"',
                      '--machine lab --run ~/dev', '--machine lab --run=*.py',
                      r"--machine lab --run=$'a\x7cb'"):
            with self.subTest(flags=flags):
                self.assertRefused(f'docket step create Check --action Check {flags} --expect ok --then Done')


class HerdrUpstreamQuestions(unittest.TestCase):
    incident = "Open an issue on Herdr's public project asking for an hc option that never starts a server"
    question = 'docket question new --ticket docket-c9s --kind confirm'

    def test_refuses_upstream_proposal_in_title_or_ask(self):
        proposal = shlex.quote(self.incident)
        for command in (
            f'{self.question} --title {proposal}',
            f'{self.question} --title "Next steps" --ask {proposal}',
            f'{self.question} --title={proposal}',
            "docket-cli question new --kind confirm --title 'File a FEATURE REQUEST upstream with HERDR'",
            f'{self.question} --title "Next steps" --ask={proposal}',
            f"{self.question} --title 'Approve filing a Herdr issue?'",
            f"{self.question} --ask 'Can I request a feature from Herdr upstream?' --title 'Next steps'",
            f"{self.question} --title 'Should we ask Herdr for a new feature?'",
            f"{self.question} --title 'Open an issue in the Herdr repo?'",
            f'command docket --json question new --kind confirm --title {proposal}',
        ):
            with self.subTest(command=command):
                result = invoke(command)
                self.assertEqual(result.returncode, 2, result.stderr)
                self.assertEqual(result.stderr, 'BLOCKED: Solve it in docket or the skills, or record the gap '
                                 'on the ticket; do not ask the owner to request it upstream.\n'
                                 f'Command: {command}\n')

    def test_allows_other_questions_and_messages(self):
        proposal = shlex.quote(self.incident)
        for command in (
            "docket question new --kind design --title 'Offline machine tab: where should the offline icon go?'",
            "docket question new --kind design --title 'Which Herdr key should open the workspace?'",
            f"{self.question} --title {shlex.quote(self.incident.replace('Herdr', 'another project'))}",
            f'{self.question} --title "Next steps" --option {proposal}',
            f"{self.question} --title 'Should I open a docket issue about Herdr integration?'",
            f"{self.question} --title 'Should I file a feature request with another project about Herdr?'",
            f"{self.question} --title 'Can I open a feature in Herdr to check the keybinding?'",
            f"{self.question} --title 'Can we ask Herdr for help with the current keybinding?'",
            f'hc send t42 {proposal}',
            f'docket note docket-c9s {proposal}',
            f'docket note docket-c9s {shlex.quote(f"{self.question} --title {proposal}")}',
            f'{self.question} --title {proposal} --help',
        ):
            with self.subTest(command=command):
                result = invoke(command)
                self.assertEqual(result.returncode, 0, result.stderr)


class RefusalText(unittest.TestCase):
    def test_script_destination(self):
        ordinary = 'Owner action or unclear target: ask the owner through a docket question.'
        unclear = ('The guard could not tell where this script writes. Write the file with the file tool '
                   'or split the command so the destination is a literal path.')
        with tempfile.TemporaryDirectory() as home:
            env = dict(HOOK_ENV, HOME=home, XDG_RUNTIME_DIR=home)
            for command, message in [
                ("python -c \"open(dest, 'w').write('questions/q.md')\"", unclear),
                ("python -c \"dest = '.git/docket/build-limit'; dest.unlink()\"", unclear),
                ("python -c \"Path(dest).touch() # steps/s\"", unclear),
                ("python -c \"open('questions/q.md',\"", unclear),
                ("python - <<'PY'\nopen(dest, 'a') # docket/config.toml\nPY", unclear),
                ("node -e \"fs.writeFileSync('questions/q.md', data)\"", unclear),
                ("python -c \"os.system('touch questions/q.md')\"", unclear),
                ("python -c \"subprocess.run('touch steps/s', shell=True)\"", unclear),
                ("python -c \"open('questions/q.md', 'w')\"", ordinary),
                ('docket go demo-1 --owner', ordinary),
                ('git reset --hard', 'git reset --hard destroys worktree state.'),
            ]:
                with self.subTest(command=command):
                    payload = json.dumps({'cwd': home, 'tool_input': {'command': command}})
                    result = subprocess.run(['bash', HOOK], input=payload, env=env, text=True, capture_output=True)
                    self.assertEqual(result.returncode, 2)
                    self.assertEqual(result.stderr, f'BLOCKED: {message}\nCommand: {command}\n')


class ClaudePlugins(unittest.TestCase):
    def assertOwnerOnly(self, command):
        payload = json.dumps({'tool_input': {'command': command}})
        result = subprocess.run(['bash', HOOK], input=payload, env=HOOK_ENV, text=True, capture_output=True)
        self.assertEqual(result.returncode, 2)
        self.assertEqual(result.stderr, 'BLOCKED: leave Claude plugin installs to the owner, '
                         f'with no sessions open\nCommand: {command}\n')

    def test_plugin_changes(self):
        for action in [
            'install demo', 'i demo', 'enable demo', 'disable --all', 'update demo',
            'uninstall demo', 'remove demo', 'init demo', 'new demo', 'prune', 'autoremove',
            'marketplace add org/demo', 'marketplace remove demo', 'marketplace rm demo',
            'marketplace update',
        ]:
            with self.subTest(action=action):
                self.assertOwnerOnly(f'claude plugin {action}')

    def test_wrappers_and_options(self):
        for command in [
            'claude --verbose --model sonnet plugins i demo',
            'claude --name --help plugin install demo',
            'claude --name plugin plugin install demo', 'claude plugin install demo -- --help',
            'command /usr/bin/claude --settings=demo plugin enable demo',
            'sh -c "claude plugin update demo"', 'eval "claude plugin uninstall demo"',
            'xargs -n 1 claude plugin install', 'sudo -u user env A=1 timeout 5 claude plugin disable demo',
            'find . -exec claude plugin marketplace add {} +',
            'echo "$(claude plugin install demo)"', 'cl"au"de plug"in" in"stall" demo',
            'claude plugin install "unterminated',
        ]:
            with self.subTest(command=command):
                self.assertOwnerOnly(command)

    def test_inspection_and_messages(self):
        for command in [
            'claude plugin list', 'claude plugins marketplace list', 'claude plugin details install',
            'claude plugin --help', 'claude plugin help install', 'claude plugin install --help',
            'claude plugin marketplace help rm',
            'claude plugin marketplace rm -h', 'claude --version', 'claude update',
            'claude plugin install "--help"', 'claude --verbose mcp plugin install',
            'claude plugin configure demo', 'claude plugin validate demo',
            'claude -p "claude plugin install demo"', 'claude mcp add plugin install',
            'docket note demo-1 "claude plugin install demo"',
            'hc send t42 "avoid claude plugin marketplace rm demo"',
        ]:
            with self.subTest(command=command):
                self.assertEqual(run(command), 0)


class RemovalCommands(unittest.TestCase):
    def test_message_text_is_data(self):
        for command in [
            'hc send t42 "git rm old.txt next"',
            'docket new "Cleanup" --body "git rm old.txt next"',
            'echo "example: git rm -f old.txt"',
            "echo '$(rm x); `rm x`'",
            'echo "literal ; rm x"',
            'sh -c \'echo "mention rm here"\'',
            'xargs echo "mention rm here"',
            'docket note demo-1 "Avoid rm here"',
            "git commit -m 'document rm usage'",
        ]:
            with self.subTest(command=command):
                self.assertEqual(run(command), 0)

    def test_explicit_removal_and_unforced_git_subcommand_pass(self):
        self.assertEqual(run('git rm old.txt'), 0)
        self.assertEqual(run('/usr/bin/rm old.txt'), 0)
        self.assertEqual(run('/bin/rm old.txt'), 0)

    def test_refusal_names_an_rm_that_exists(self):
        payload = json.dumps({'tool_input': {'command': 'rm x'}})
        result = subprocess.run(['bash', HOOK], input=payload, env=HOOK_ENV, text=True, capture_output=True)
        path = re.search(r'use (\S+) only', result.stderr)[1]
        self.assertTrue(os.access(path, os.X_OK), path)
        self.assertEqual(run(f'{path} x'), 0)

    def test_refusals_identify_the_rule(self):
        for command, reason in [
            ('rm x', 'bare rm is blocked'),
            ('git -c color.ui=false rm -rf old.txt', 'git rm --force discards'),
            ('echo "unterminated rm x', 'could not parse shell command'),
        ]:
            with self.subTest(command=command):
                payload = json.dumps({'tool_input': {'command': command}})
                result = subprocess.run(['bash', HOOK], input=payload, env=HOOK_ENV, text=True, capture_output=True)
                self.assertEqual(result.returncode, 2)
                self.assertTrue(result.stderr.startswith(f'BLOCKED: {reason}'), result.stderr)

    def test_executable_words_are_refused(self):
        for command in [
            'rm x', 'true; rm x', 'true && rm x', 'false || rm x', 'echo x | rm x',
            'true\nrm x', 'true & rm x', r'\rm x', 'r"m" x', 'X=1 rm x',
            'echo $(rm x)', 'echo "$(rm x)"', 'echo `rm x`', 'echo "`rm x`"',
            "sh -c 'rm x'", 'bash -lc "rm x"', 'zsh -c "true; rm x"',
            'eval "rm x"', 'xargs rm', 'xargs -n 1 rm', 'xargs sh -c "rm x"',
            'git rm -f old.txt', 'git -C repo rm old.txt --force',
            'echo "unterminated rm x', 'echo "$(rm x"',
            'command rm x', 'env A=1 rm x', 'xargs -0 -P 2 rm x',
        ]:
            with self.subTest(command=command):
                self.assertEqual(run(command), 2)


# Frozen verdicts from master 444fe27e: no Git checkout or moving branch needed in CI.
MASTER_ALLOWED = [
    'echo perform the format', 'print -l ${(f)x} # confirm',
    'print -l ${(f)x} "rm example"', 'hc rm t12', 'git rm old.txt',
    'docket dep rm a b', 'docket help dep rm', 'find . -exec /usr/bin/rm {} +',
    'find . -exec echo "rm x" {} +', 'ssh host "echo ok"',
    'ssh -p 2222 host "rm x"', 'watch -n 2 "rm x"', 'parallel "rm {}" ::: a',
    'time "rm" x', 'find . -exec sh -c "rm x" {} +',
    'env git rm old.txt', 'timeout 10 hc rm t12', 'nice -n 5 "rm" x',
    'timeout 2 "rm" x', 'doas -u root "rm" x', r'find . -okdir "rm" {} \;',
]
MASTER_BLOCKED = [
    'echo rm x', 'find . -name x -exec rm {} +', r'find . -execdir rm {} \;',
    r'find . -ok rm {} \;', r'find . -okdir rm {} \;',
    r'find . -exec echo {} \; -exec rm {} +',
    'time rm x', '/usr/bin/time -p rm x', 'nice -n 5 rm x', 'timeout 3 rm x',
    'watch rm x', 'parallel rm {} ::: a', 'doas -u root rm x', 'ssh host rm x',
    'ls | while read f; do rm "$f"; done', 'f() { rm x; }; f',
    'hc send t1 "git rm docs/ROADMAP.md then go"', 'echo "mention rm here"',
    'ssh host "echo mention rm here"', 'print -l ${(f)x}; rm x',
]
# The only intentional differences: quoted prose passes; quoted executable words do not.
CHANGES = {
    'hc send t1 "git rm docs/ROADMAP.md then go"': 0,
    'echo "mention rm here"': 0,
    'ssh -p 2222 host "rm x"': 2,
    'watch -n 2 "rm x"': 2,
    'parallel "rm {}" ::: a': 2,
    'time "rm" x': 2,
    'nice -n 5 "rm" x': 2,
    'timeout 2 "rm" x': 2,
    'doas -u root "rm" x': 2,
    r'find . -okdir "rm" {} \;': 2,
    'find . -exec sh -c "rm x" {} +': 2,
}


class MasterComparison(unittest.TestCase):
    def test_only_documented_changes(self):
        differences = {}
        for before, commands in [(0, MASTER_ALLOWED), (2, MASTER_BLOCKED)]:
            for command in commands:
                after = run(command)
                if after != before:
                    differences[command] = after
        self.assertDictEqual(differences, CHANGES)


class HcRm(unittest.TestCase):
    def test_terminal_removal_passes(self):
        for command in [
            "hc rm t130",
            "hc kill t130 && hc rm t130",
            "for t in a b; do hc rm $t; done",
            "for t in t13{0..4}; do hc kill $t && hc rm $t; done",
            'for t in a b; do hc rm "${t}"; done',
        ]:
            with self.subTest(command=command):
                self.assertEqual(run(command), 0)

    def test_file_removal_is_still_refused(self):
        for command in [
            "rm x",
            "for f in a b; do rm $f; done",
            "hc rm t130; rm x",
            "hc rm $t x",
            "hc rm $(cat list)",
        ]:
            with self.subTest(command=command):
                self.assertEqual(run(command), 2)


class DestructiveGitCommands(unittest.TestCase):
    RULES = {
        'reset --hard HEAD': 'git reset --hard destroys worktree state.',
        'clean -fd': 'git clean with force can delete untracked work.',
        'branch -D demo': 'git branch -D force-deletes branches.',
        'checkout .': 'broad git checkout/restore can discard local changes.',
        'restore --source=HEAD file': 'broad git checkout/restore can discard local changes.',
    }

    @classmethod
    def setUpClass(cls):
        scratch = tempfile.TemporaryDirectory(dir=HOOK_ENV['HOME'])
        cls.addClassCleanup(scratch.cleanup)
        cls.repo = Path(scratch.name)
        subprocess.run(['git', 'init', '-q', cls.repo], env=HOOK_ENV, check=True)

    def assertRefused(self, command, reason, *, env=None):
        result = invoke(command, cwd=self.repo, env=env)
        self.assertEqual(result.returncode, 2, result.stderr)
        self.assertTrue(result.stderr.startswith(f'BLOCKED: {reason}\n'), result.stderr)

    def test_message_text_is_data(self):
        for args in self.RULES:
            for template in (
                "git commit -m 'avoid git {} next time'",
                'hc send t42 "avoid git {} next time"',
                'docket note demo-1 "avoid git {} next time"',
            ):
                command = template.format(args)
                with self.subTest(command=command):
                    result = invoke(command, cwd=self.repo)
                    self.assertEqual(result.returncode, 0, result.stderr)

    def test_literal_refusals(self):
        for args, reason in self.RULES.items():
            for template in (
                'git {}',
                'env DEMO=1 git {}',
                'nice -n 5 git {}',
                'command git {}',
                'timeout 5 git {}',
                "sh -c 'true; git {}'",
                "bash -c 'true; git {}'",
                "eval 'true; git {}'",
                'xargs git {}',
                'true && git {}',
                'true; git {}',
                'echo ok | git {}',
            ):
                command = template.format(args)
                with self.subTest(command=command):
                    self.assertRefused(command, reason)

    def test_git_path_and_computed_name_refusals(self):
        for args, reason in self.RULES.items():
            for template in (
                '/usr/bin/git {}', 'git -C . {}', 'g=git; "$g" {}',
                "sh -c 'git {}'", "bash -c 'git {}'", "eval 'git {}'",
            ):
                command = template.format(args)
                with self.subTest(command=command):
                    self.assertRefused(command, reason)

    def test_unresolved_words_and_invalid_shell(self):
        for args, reason in self.RULES.items():
            subcommand = args.split()[0]
            for command in (
                f'git {subcommand} "$flag"',
                f'sh -c "git {subcommand} $flag"',
                f'git {args} "unterminated',
            ):
                with self.subTest(command=command):
                    self.assertRefused(command, reason)

    def test_safe_neighbours(self):
        for args in ('reset --soft HEAD', 'clean -n', 'branch -d demo', 'checkout demo'):
            with self.subTest(args=args):
                result = invoke(f'git {args}', cwd=self.repo)
                self.assertEqual(result.returncode, 0, result.stderr)

    def test_legacy_checks_without_a_working_shfmt(self):
        with tempfile.TemporaryDirectory() as bin_dir:
            env = isolated_tool_path(bin_dir)
            for shfmt_present in (False, True):
                if shfmt_present:
                    shfmt = Path(bin_dir, 'shfmt')
                    shfmt.write_text('#!/bin/sh\nexit 1\n')
                    shfmt.chmod(0o755)
                for args, reason in self.RULES.items():
                    for command in (f'git {args}', f'git commit -m "avoid git {args} next time"'):
                        with self.subTest(command=command, shfmt_present=shfmt_present):
                            self.assertRefused(command, reason, env=env)


class PushCommands(unittest.TestCase):
    FORM_REFUSAL = (
        "agents may only push a named feature branch with its destination spelled out: "
        "git push [-u] <remote> <branch>:<branch>."
    )
    SAME_REFUSAL = "push source and destination must be the same branch name."
    MAIN_REFUSAL = "main and master are protected; push a feature branch and open a pull request."

    def assertRefused(self, command, reason=None, env=None):
        payload = json.dumps({"cwd": os.path.expanduser("~"), "tool_input": {"command": command}})
        result = subprocess.run(["bash", HOOK], input=payload, env=env or HOOK_ENV,
                                text=True, capture_output=True)
        self.assertEqual(result.returncode, 2, f"{command!r}: {result.stderr}")
        if reason is not None:
            self.assertTrue(result.stderr.startswith(f"BLOCKED: {reason}"), f"{command!r}: {result.stderr}")

    def test_message_text_is_data(self):
        for command in [
            "git commit -m 'mention git push origin main'",
            'git commit -m "avoid git push --force origin feat/demo-1"',
            'hc send t42 "avoid git push origin main:main"',
            'docket note demo-1 "refused git push --force origin main"',
        ]:
            with self.subTest(command=command):
                result = invoke(command)
                self.assertEqual(result.returncode, 0, f"{command!r}: {result.stderr}")

    def test_allowed_feature_branch_push(self):
        for command in [
            "git push origin feat/demo-1:feat/demo-1",
            "git push -u origin feat/demo-1:feat/demo-1",
            "git push --set-upstream origin feat/demo-1:feat/demo-1",
            "git -C repo push origin feat/demo-1:feat/demo-1",
        ]:
            with self.subTest(command=command):
                result = invoke(command)
                self.assertEqual(result.returncode, 0, f"{command!r}: {result.stderr}")

    def test_refused_push_forms(self):
        for command in [
            "git push",
            "git push origin",
            "git push origin feat/demo-1",
            "git push -f origin feat/demo-1:feat/demo-1",
            "git push --force origin feat/demo-1:feat/demo-1",
            "git push --force-with-lease origin feat/demo-1:feat/demo-1",
            "git push --all",
            "git push --mirror origin",
            "git push --tags origin",
            "git push --delete origin feat/demo-1",
            "git push origin :feat/demo-1",
            "git push origin +feat/demo-1:feat/demo-1",
            "git push origin demo-1:demo-1 demo-2:demo-2",
        ]:
            with self.subTest(command=command):
                self.assertRefused(command, self.FORM_REFUSAL)

    def test_refused_same_branch_and_protected(self):
        self.assertRefused("git push origin feat/a:feat/b", self.SAME_REFUSAL)
        for branch in ("main", "master", "HEAD", "refs/heads/main", "refs/heads/master"):
            with self.subTest(branch=branch):
                self.assertRefused(f"git push origin {branch}:{branch}", self.MAIN_REFUSAL)

    def test_refused_wrappers_and_chaining(self):
        for command in [
            "env git push origin main:main",
            "nice -n 5 git push origin main:main",
            "command git push origin main:main",
            "timeout 5 git push origin main:main",
            "/usr/bin/git push origin main:main",
            'sh -c "git push origin main:main"',
            'bash -c "git push origin main:main"',
            'eval "git push origin main:main"',
            "xargs git push origin main:main",
            "true && git push origin main:main",
            "true; git push origin main:main",
            "echo ok | git push origin main:main",
            "git -C /tmp/repo push origin main:main",
            "git -C /tmp/repo push --force origin feat/demo-1:feat/demo-1",
        ]:
            with self.subTest(command=command):
                self.assertRefused(command)

    def test_refused_expansions_and_unparsable(self):
        for command in [
            "git push origin $branch:$branch",
            'git push origin "$(echo a:a)"',
            "git push origin feat/*:feat/*",
            'git push origin "unterminated',
            "$(echo git) push origin main:main",
            "g=git; $g push origin main:main",
        ]:
            with self.subTest(command=command):
                self.assertRefused(command)

    def test_shfmt_missing_fallback(self):
        with tempfile.TemporaryDirectory() as bin_dir:
            env = isolated_tool_path(bin_dir)
            self.assertRefused("git push origin main:main", self.MAIN_REFUSAL, env=env)
            self.assertRefused("git push --force origin feat/demo-1:feat/demo-1", self.FORM_REFUSAL, env=env)
            self.assertRefused("git commit -m 'mention git push origin main'", self.FORM_REFUSAL, env=env)
            payload = json.dumps({"cwd": os.path.expanduser("~"),
                                  "tool_input": {"command": "git push origin feat/demo-1:feat/demo-1"}})
            result = subprocess.run(["bash", HOOK], input=payload, env=env, text=True, capture_output=True)
            self.assertEqual(result.returncode, 0, result.stderr)


class PatternKill(unittest.TestCase):
    refusal = ('BLOCKED: pkill -f, pkill --full and killall match processes by name or command line; '
               'stop a process by its recorded PID with kill <pid>.')

    def test_pattern_and_name_kills_are_refused(self):
        for command in [
            'pkill -f closeout', 'pkill --full x', 'pkill -fx y', 'killall node',
            'true && pkill -f x', "bash -c 'pkill -f x'", 'pkill node -f', 'pkill -9 -f x',
            'find . -exec pkill -f x {} +', 'xargs pkill -f', 'sudo killall node', '/usr/bin/pkill -f x',
        ]:
            with self.subTest(command=command):
                result = invoke(command)
                self.assertEqual(result.returncode, 2, result.stderr)
                self.assertTrue(result.stderr.startswith(self.refusal), result.stderr)
                self.assertEqual(result.stderr, self.refusal + f'\nCommand: {command}\n')

    def test_recorded_pid_and_inspection_are_allowed(self):
        for command in [
            'kill 12345', 'pkill node', 'pgrep -f x', "echo 'pkill -f x'", 'hc kill t1',
            'echo killall node', 'pkill -x node',
        ]:
            with self.subTest(command=command):
                self.assertEqual(run(command), 0)


PARSER_LIMIT = 3
PARSER_TIMEOUT = 'BLOCKED: the shell parser (shfmt) did not answer within 3 seconds; the removal check refuses'


class ParserLimit(unittest.TestCase):
    """A stand-in shfmt first on PATH; the real one stays reachable as $shfmt."""

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.tools = Path(tmp.name)
        self.env = dict(HOOK_ENV, PATH=f'{self.tools}:{HOOK_ENV["PATH"]}')

    def parser(self, body):
        stub = self.tools / 'shfmt'
        stub.write_text(f'#!/bin/sh\nshfmt={shlex.quote(shutil.which("shfmt", path=HOOK_ENV["PATH"]))}\n{body}\n')
        stub.chmod(0o755)

    def hook(self, command, env=None):
        payload = json.dumps({'cwd': os.path.expanduser('~'), 'tool_input': {'command': command}})
        start = time.monotonic()
        result = subprocess.run(['bash', HOOK], input=payload, env=env or self.env, text=True,
                                capture_output=True, timeout=20)
        return result, time.monotonic() - start

    def assertTimedOut(self, command):
        result, elapsed = self.hook(command)
        self.assertEqual(result.returncode, 2, result.stderr)
        self.assertTrue(result.stderr.startswith(PARSER_TIMEOUT), result.stderr)
        self.assertEqual(result.stderr, result.stderr.split('\n', 1)[0] + f'\nCommand: {command}\n')
        self.assertNotIn('Traceback', result.stderr)
        return elapsed

    def test_slow_parser_keeps_verdicts(self):
        # Seconds to start under load is an answer, not an outage.
        self.parser('sleep 1.2\nexec "$shfmt" "$@"')
        result, _ = self.hook('/usr/bin/rm /tmp/x')
        self.assertEqual(result.returncode, 0, result.stderr)
        result, _ = self.hook('rm x')
        self.assertEqual(result.returncode, 2)
        self.assertTrue(result.stderr.startswith('BLOCKED: bare rm is blocked'), result.stderr)

    def test_hung_parser_refuses_promptly(self):
        self.parser('exec sleep 30')
        elapsed = self.assertTimedOut('/usr/bin/rm /tmp/x')
        self.assertLess(elapsed, PARSER_LIMIT + 2)

    def test_parses_share_one_limit(self):
        # Each parse answers within the limit; four nested parses together do not.
        self.parser('sleep 1.2\nexec "$shfmt" "$@"')
        self.assertTimedOut('''bash -c "bash -c 'bash -c /usr/bin/rm\\ /tmp/x'"''')

    def test_dialects_share_one_limit(self):
        # Bash fails slowly, then zsh answers slowly: together they exceed the one limit.
        self.parser('sleep 1.6\n[ "$2" = zsh ] || exit 1\nexec "$shfmt" "$@"')
        self.assertTimedOut('/usr/bin/rm /tmp/x')

    def test_missing_or_failing_parser_still_refuses(self):
        tools = self.tools / 'no-shfmt'
        tools.mkdir()
        for name in ('bash', 'cat', 'dirname', 'grep', 'jq', 'python3', 'docket'):
            (tools / name).symlink_to(shutil.which(name, path=HOOK_ENV['PATH']))
        for env in (dict(self.env, PATH=str(tools)), None):
            if env is None:
                self.parser('exit 1')
            with self.subTest(missing=env is not None):
                result, _ = self.hook('/usr/bin/rm /tmp/x', env)
                self.assertEqual(result.returncode, 2)
                self.assertTrue(result.stderr.startswith(
                    'BLOCKED: could not parse shell command for removal checks.'), result.stderr)


if __name__ == "__main__":
    unittest.main()
