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

    def test_skill_links_preserve_uninstalled_packages_and_detect_drift(self):
        module = load('release_links', 'tools/check_release.py')
        package = self.home / 'checkout'
        skill = package / 'sample'
        skill.mkdir(parents=True)
        (skill / 'SKILL.md').touch()
        links = self.home / 'links'
        links.mkdir()
        self.assertEqual(module.check_skill_links(package, links), [])
        ref = links / 'sample'
        ref.symlink_to(skill)
        self.assertEqual(module.check_skill_links(package, links), [])
        ref.unlink()
        ref.symlink_to(self.home / 'missing')
        self.assertIn('BROKEN SYMLINK', module.check_skill_links(package, links)[0])
        ref.unlink()
        ref.symlink_to(self.home)
        self.assertIn('DRIFT SYMLINK', module.check_skill_links(package, links)[0])
        ref.unlink()
        ref.mkdir()
        self.assertIn('UNLINKED COPY', module.check_skill_links(package, links)[0])

    def test_default_link_check_reads_the_managed_skill_directory(self):
        module = load('release_default_links', 'tools/check_release.py')
        package = self.home / 'checkout'
        skill = package / 'sample'
        skill.mkdir(parents=True)
        (skill / 'SKILL.md').touch()
        links = self.home / '.local/share/agentctl/skills'
        links.mkdir(parents=True)
        with patch.object(module.Path, 'home', return_value=self.home):
            (links / 'sample').symlink_to(skill)
            self.assertEqual(module.check_skill_links(package), [])
            (links / 'sample').unlink()
            (links / 'sample').symlink_to(self.home / 'missing')
            self.assertIn('BROKEN SYMLINK', module.check_skill_links(package)[0])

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

    def test_x_search_usage_logging_balance_and_stats(self):
        module = load('x_search_cli', 'x-search/scripts/search.py')
        log_file = self.home / 'x-search-usage.jsonl'
        responses = [
            {'balance_usd': 10.0},
            {
                'tweets': [
                    {
                        'id_str': '12345',
                        'user': {'screen_name': 'opencode', 'name': 'OpenCode'},
                        'tweet_created_at': 'Tue Dec 08 09:00:00 +0000 2026',
                        'full_text': 'Released v2',
                        'favorite_count': 42,
                    }
                ],
                'next_cursor': 'cur-2',
            },
            {'balance_usd': 9.9998},
            {'balance_usd': 9.9998},
            {'balance_usd': 9.9998},
        ]

        class FakeResp:
            def __init__(self, payload):
                self._payload = payload
            def read(self):
                return json.dumps(self._payload).encode('utf-8')
            def __enter__(self):
                return self
            def __exit__(self, *exc):
                return False

        def fake_urlopen(req, timeout=30):
            return FakeResp(responses.pop(0))

        env = {'SOCIALDATA_API_KEY': 'test-key-not-secret', 'X_SEARCH_USAGE_LOG': str(log_file)}
        with patch.dict(os.environ, env, clear=True), patch.object(module.urllib.request, 'urlopen', side_effect=fake_urlopen):
            out = io.StringIO()
            with patch.object(sys, 'stdout', out):
                rc = module.main(['from:opencode', '--caller', 'mint'])
            self.assertEqual(rc, 0)
            payload = json.loads(out.getvalue())
            self.assertEqual(len(payload['posts']), 1)
            self.assertEqual(payload['posts'][0]['url'], 'https://x.com/opencode/status/12345')

            # Verify JSONL usage log recorded exact cost delta without leaking key
            raw_log = log_file.read_text(encoding='utf-8')
            self.assertNotIn('test-key-not-secret', raw_log)
            rec = json.loads(raw_log.strip())
            self.assertEqual(rec['caller'], 'mint')
            self.assertEqual(rec['status'], 200)
            self.assertEqual(rec['posts_count'], 1)
            self.assertEqual(rec['cost_usd'], 0.0002)

            # Verify --balance --json
            bal_out = io.StringIO()
            with patch.object(sys, 'stdout', bal_out):
                rc_bal = module.main(['--balance', '--json'])
            self.assertEqual(rc_bal, 0)
            self.assertEqual(json.loads(bal_out.getvalue())['balance_usd'], 9.9998)

            # Verify --stats --json
            stats_out = io.StringIO()
            with patch.object(sys, 'stdout', stats_out):
                rc_stats = module.main(['--stats', '--json'])
            self.assertEqual(rc_stats, 0)
            stats = json.loads(stats_out.getvalue())
            self.assertEqual(stats['balance_usd'], 9.9998)
            self.assertTrue(stats['balance_live'])
            self.assertEqual(stats['today']['calls'], 1)
            self.assertEqual(stats['today']['by_caller']['mint']['cost_usd'], 0.0002)


if __name__ == '__main__':
    unittest.main()
