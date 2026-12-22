"""Check the guard's declaration without using the live Docket config."""
import json
import os
from pathlib import Path
import runpy
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

SCRIPT = Path(__file__).resolve().with_name('docket-owner.py')
OWNER = runpy.run_path(str(SCRIPT))
V1_KEYS = [
    'checkout', 'config', 'data', 'data_root', 'git_common', 'owner_commands',
    'owner_flags', 'owner_ui_send', 'projects', 'projects_local',
]


class DocketContractTests(unittest.TestCase):
    def setUp(self):
        home = self.enterContext(tempfile.TemporaryDirectory())
        self.home = Path(home)
        self.xdg = self.home / 'xdg'
        self.enterContext(patch.dict(os.environ, HOME=home, XDG_CONFIG_HOME=str(self.xdg)))
        self.declaration = self.home / '.config/docket/consumer-contract/guard-hook.json'

    def test_extra_key_is_not_understood(self):
        self.assertEqual(OWNER['unknown_guard_paths_keys']([*V1_KEYS, 'projects_extra']), {'projects_extra'})

    def test_writer_refuses_unknown_key_without_creating_a_declaration(self):
        with self.assertRaisesRegex(ValueError, 'projects_extra'):
            OWNER['declare_contract']({'version': 1, 'guard_paths_keys': [*V1_KEYS, 'projects_extra']})
        self.assertFalse(self.declaration.exists())

    def test_v1_declares_under_home_not_xdg(self):
        OWNER['declare_contract']({'version': 1, 'guard_paths_keys': V1_KEYS})
        self.assertTrue(self.declaration.is_file())
        self.assertEqual(self.declaration.read_text(), '{"version":1}\n')
        self.assertFalse(self.xdg.exists())

    def cli(self, mode):
        return subprocess.run([sys.executable, '-B', SCRIPT, mode], capture_output=True, text=True,
                              env=dict(os.environ, DOCKET_DIR=str(self.home / 'source'), PATH=str(self.home)))

    def source_contract(self):
        source = self.home / 'source/crates/docket-core/src/consumer_contract.json'
        source.parent.mkdir(parents=True)
        source.write_text(json.dumps({'version': 1, 'guard_paths_keys': V1_KEYS}))

    def test_declaring_command_falls_back_to_the_checkout_when_docket_is_unavailable(self):
        self.source_contract()
        result = self.cli('--declare-contract')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.declaration.read_text(), '{"version":1}\n')

    def test_declaring_command_uses_contract_from_docket_when_available(self):
        self.source_contract()
        docket = self.home / 'docket'
        contract = json.dumps({'version': 1, 'guard_paths_keys': [*V1_KEYS, 'projects_extra']})
        docket.write_text(f'#!/bin/sh\n[ "$*" = "contract --json" ] || exit 1\nprintf "%s\\n" \'{contract}\'\n')
        docket.chmod(0o755)
        result = self.cli('--declare-contract')
        self.assertNotEqual(result.returncode, 0)
        self.assertIn('projects_extra', result.stderr)
        self.assertFalse(self.declaration.exists())

    def test_declaring_command_skips_without_docket_or_checkout(self):
        result = self.cli('--declare-contract')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout.splitlines(), [
            'Skipping Docket guard hook declaration: docket is not on PATH and the checkout is missing',
        ])
        self.assertEqual(result.stderr, '')
        self.assertFalse(self.declaration.exists())

    def test_declaring_command_fails_when_checkout_has_no_contract(self):
        (self.home / 'source').mkdir()
        result = self.cli('--declare-contract')
        self.assertNotEqual(result.returncode, 0)
        self.assertIn('Cannot read docket contract --json or the checkout contract', result.stderr)
        self.assertFalse(self.declaration.exists())

    def test_declaring_command_fails_with_old_docket_and_no_checkout(self):
        docket = self.home / 'docket'
        docket.write_text('#!/bin/sh\nexit 1\n')
        docket.chmod(0o755)
        result = self.cli('--declare-contract')
        self.assertNotEqual(result.returncode, 0)
        self.assertIn('Cannot read docket contract --json or the checkout contract', result.stderr)
        self.assertFalse(self.declaration.exists())

    def test_writer_does_not_claim_support_for_a_new_contract_version(self):
        with self.assertRaisesRegex(ValueError, 'supports Docket consumer contract v1'):
            OWNER['declare_contract']({'version': 2, 'guard_paths_keys': V1_KEYS})
        self.assertFalse(self.declaration.exists())

    def test_doctor_skips_without_docket_even_with_a_checkout(self):
        self.source_contract()
        result = self.cli('--check-contract')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout.splitlines(), [
            '  Skipping Docket guard hook declaration check: docket is not on PATH',
        ])
        self.assertEqual(result.stderr, '')

    def test_doctor_rejects_missing_and_mismatched_declarations(self):
        docket = self.home / 'docket'
        docket.write_text('#!/bin/sh\nexit 99\n')
        docket.chmod(0o755)
        missing = self.cli('--check-contract')
        self.assertNotEqual(missing.returncode, 0)
        self.assertIn('Missing or mismatched', missing.stderr)
        self.declaration.parent.mkdir(parents=True)
        for text in ('{"version":2}', '{"version":true}', '{"version":0,"version":1}'):
            with self.subTest(text=text):
                self.declaration.write_text(text)
                mismatch = self.cli('--check-contract')
                self.assertNotEqual(mismatch.returncode, 0)
                self.assertIn('Missing or mismatched', mismatch.stderr)
        self.declaration.write_text('{"version":1}')
        result = self.cli('--check-contract')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn('declares consumer contract v1', result.stdout)
