"""Offline acceptance of configuration boundaries and claimed send evidence."""
import importlib.util
import io
import json
import os
from pathlib import Path
import sys
import tempfile
import types
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parent.parent


def load(name, rel):
    spec = importlib.util.spec_from_file_location(name, ROOT / rel)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class PublicHelperTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.home = Path(self.tmp.name)
        self.home_patch = patch.object(Path, 'home', return_value=self.home)
        self.home_patch.start()
        self.addCleanup(self.home_patch.stop)
        self.addCleanup(self.tmp.cleanup)

    def configure(self, value):
        p = self.home / '.config/personal-skills/settings.json'
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(json.dumps(value))

    def test_fresh_install_has_no_preconfigured_accounts(self):
        module = load('empty_accounts', 'saved-content-review/scripts/state.py')
        self.assertEqual(module.ACCOUNTS, {'xhs': '', 'douyin': '', 'bilibili': ''})
        self.assertFalse(module.nonblocking_unavailable({'platform': 'xhs', 'account': ''}))

    def test_explicit_account_configuration_is_loaded(self):
        self.configure({'saved_content_review': {'accounts': {'xhs': 'fixture-owner'}}})
        module = load('configured_accounts', 'saved-content-review/scripts/state.py')
        self.assertEqual(module.ACCOUNTS['xhs'], 'fixture-owner')
        self.assertEqual(module.ACCOUNTS['douyin'], '')

    def test_asr_origin_and_credential_binding_are_explicit(self):
        # The test needs no provider package or network; the module only references
        # requests while executing, so supply a harmless stub during import.
        with patch.dict(sys.modules, {'requests': types.SimpleNamespace(RequestException=Exception)}):
            module = load('voice_origin', 'voice-memo-notion/scripts/transcribe.py')
        self.assertEqual(module.ORIGIN, '')
        self.assertIsNone(module.RATE)
        with self.assertRaises(RuntimeError):
            module.configured_origin()
        for value in ['http://dashscope.aliyuncs.com', 'https://unrelated.example', 'https://dashscope.aliyuncs.com/private', 'https://dashscope.aliyuncs.com@unrelated.example']:
            module.ORIGIN = value
            with self.assertRaises(RuntimeError):
                module.configured_origin()
        module.ORIGIN = 'https://dashscope.aliyuncs.com'
        self.assertEqual(module.configured_origin(), module.ORIGIN)
        with patch.dict(os.environ, {}, clear=True), patch.object(module.subprocess, 'run') as command:
            with self.assertRaises(RuntimeError):
                module.keychain_key()
        command.assert_not_called()

    def test_release_check_finds_private_home_and_broken_reference(self):
        module = load('release_check', 'tools/check_release.py')
        package = self.home / 'release'
        skill = package / 'sample'
        skill.mkdir(parents=True)
        (package / 'LICENSE').write_text('fixture license')
        (skill / 'SKILL.md').write_text('---\nname: sample\ndescription: "Use for fixture checks"\n---\n[missing](missing.md)\n' + '/Users/' + 'someone' + '/private\n')
        errors, _, _ = module.check(package)
        self.assertTrue(any('machine-specific home' in item for item in errors))
        self.assertTrue(any('unresolved' in item for item in errors))

    def test_release_check_enforces_anchors_orphans_readme_secrets_and_budgets(self):
        module = load('release_check_strict', 'tools/check_release.py')
        package = self.home / 'strict_release'
        skill = package / 'sample'
        (skill / 'references').mkdir(parents=True)
        (skill / 'agents').mkdir(parents=True)
        (package / 'LICENSE').write_text('MIT')
        (package / 'README.md').write_text('# Skills\n\n| `ghost` | missing |\n')
        fake_ip = '.'.join(['47', '92', '10', '20'])
        (skill / 'SKILL.md').write_text(
            '---\nname: sample\ndescription: "Fixture skill"\n---\n'
            f'See [bad anchor](references/used.md#does-not-exist) and host {fake_ip}.\n'
            + ('x' * 10200) + '\n'
        )
        (skill / 'references' / 'used.md').write_text('# Real Heading\n\nOk.\n')
        (skill / 'references' / 'orphan.md').write_text('# Orphan\n\nNever linked.\n')
        (skill / 'agents' / 'openai.yaml').write_text('bad_key:\n  foo: bar\n')
        errors, _, _ = module.check(package, strict_hygiene=True)
        joined = '\n'.join(errors)
        self.assertIn('broken markdown anchor', joined)
        self.assertIn(fake_ip, joined)
        self.assertIn('orphan.md', joined)
        self.assertIn('missing top-level skill `sample`', joined)
        self.assertIn('stale skill `ghost`', joined)
        self.assertIn('unexpected top-level keys', joined)
        self.assertIn('max_skill_md budget', joined)
        self.assertIn('avg_md_per_skill budget', joined)

    def test_release_check_budgets_are_pinned(self):
        module = load('release_check_budgets', 'tools/check_release.py')
        self.assertEqual(
            module.FILE_BYTE_BUDGETS,
            {
                'agents_md': 2200,
                'max_skill_md': 9000,
                'max_reference_md': 11000,
                'avg_md_per_skill': 10000,
            },
        )

    def test_release_check_preserves_learn_implicit_invocation_policy(self):
        module = load('release_check_learn', 'tools/check_release.py')
        package = self.home / 'learn_release'
        skill = package / 'learn'
        (skill / 'agents').mkdir(parents=True)
        (package / 'LICENSE').write_text('MIT')
        (skill / 'SKILL.md').write_text('---\nname: learn\ndescription: "Capture lessons"\n---\nBody.\n')
        (skill / 'agents' / 'openai.yaml').write_text('policy:\n  allow_implicit_invocation: true\n')
        errors, _, _ = module.check(package)
        self.assertTrue(any('allow_implicit_invocation: false' in e for e in errors))

    def test_shop_search_fresh_install_and_argv_translation(self):
        module = load('shop_search_cli', 'shop-search/scripts/search.py')
        with patch.dict(os.environ, {}, clear=True), patch.object(module.shutil, 'which', return_value=None):
            self.assertIsNone(module.resolve_shop_research_bin())
            buf = io.StringIO()
            with patch.object(sys, 'stdout', buf):
                rc = module.main(['status'])
            self.assertEqual(rc, 1)
            payload = json.loads(buf.getvalue())
            self.assertEqual(payload['status'], 'error')
        self.assertEqual(
            module.translate_argv(['jd', 'SN850X 4TB', '--limit', '5']),
            ['search', 'SN850X 4TB', '--platforms', 'jd', '--limit', '5'],
        )
        self.assertEqual(
            module.translate_argv(['search', 'SN850X 4TB', '--platforms', 'all']),
            ['search', 'SN850X 4TB', '--platforms', 'all'],
        )


if __name__ == '__main__':
    unittest.main()
