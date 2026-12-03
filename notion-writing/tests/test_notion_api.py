"""Offline tests for notion-writing/scripts/notion_api.py using fictional fixtures."""
from __future__ import annotations

import importlib.util
import io
import json
import os
from pathlib import Path
import tempfile
import unittest
from urllib.error import HTTPError
from unittest.mock import patch

SCRIPT_PATH = Path(__file__).resolve().parent.parent / "scripts" / "notion_api.py"
FIXTURE_UUID = "12345678-1234-5678-1234-567812345678"


def load_module():
    spec = importlib.util.spec_from_file_location("notion_api", SCRIPT_PATH)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class FakeResponse:
    def __init__(self, payload: dict):
        self._data = json.dumps(payload).encode("utf-8")

    def read(self):
        return self._data

    def __enter__(self):
        return self

    def __exit__(self, *args):
        return False


class NotionApiTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.home = Path(self.tmp.name)
        self.mod = load_module()
        self.token_path = self.home / ".config/notion-api/token"
        self.mod.TOKEN_FILE = self.token_path
        self.addCleanup(self.tmp.cleanup)

    def write_token(self, value="ntn_fixture_token", mode=0o600):
        self.token_path.parent.mkdir(parents=True, exist_ok=True)
        self.token_path.write_text(value + "\n", encoding="utf-8")
        os.chmod(self.token_path, mode)

    def test_missing_credential_fails_closed_on_fresh_install(self):
        with self.assertRaises(self.mod.Failure) as ctx:
            self.mod.credential()
        self.assertEqual(ctx.exception.code, "setup_required")
        # Confirm separate path from notion-trash
        self.assertNotIn("notion-trash", str(self.token_path))

    def test_unsafe_token_permissions_and_symlink_rejected(self):
        self.write_token(mode=0o644)
        with self.assertRaises(self.mod.Failure) as ctx:
            self.mod.credential()
        self.assertEqual(ctx.exception.code, "unsafe_credential_file")

        real_file = self.home / "real_token"
        real_file.write_text("ntn_fixture_token\n", encoding="utf-8")
        os.chmod(real_file, 0o600)
        self.token_path.unlink()
        self.token_path.symlink_to(real_file)
        with self.assertRaises(self.mod.Failure) as ctx:
            self.mod.credential()
        self.assertEqual(ctx.exception.code, "unsafe_credential_file")

    def test_target_validation_rejects_untrusted_hosts(self):
        self.assertEqual(self.mod.notion_id(FIXTURE_UUID), FIXTURE_UUID)
        self.assertEqual(
            self.mod.notion_id(f"https://www.notion.so/Sample-Page-{FIXTURE_UUID.replace('-', '')}"),
            FIXTURE_UUID,
        )
        for bad in (
            "",
            "http://www.notion.so/" + FIXTURE_UUID,
            "https://evil.example/" + FIXTURE_UUID,
            "https://user:pass@www.notion.so/" + FIXTURE_UUID,
            "https://www.notion.so/no-id-here",
        ):
            with self.assertRaises(self.mod.Failure):
                self.mod.notion_id(bad)

    def test_fixed_origin_and_redirect_rejection(self):
        self.write_token()
        redirect_err = HTTPError(
            "https://api.notion.com/v1/pages/" + FIXTURE_UUID,
            302,
            "Found",
            hdrs={"Location": "https://evil.example/steal"},
            fp=io.BytesIO(b""),
        )

        class FakeOpener:
            def open(self, req, timeout=20):
                self_req_urls.append((req.full_url, req.get_method(), req.headers.get("Notion-version")))
                raise redirect_err

        self_req_urls = []
        with patch.object(self.mod, "build_opener", return_value=FakeOpener()):
            with self.assertRaises(self.mod.Failure) as ctx:
                self.mod.get_resource(FIXTURE_UUID)
        self.assertEqual(ctx.exception.code, "redirect_rejected")
        self.assertEqual(self_req_urls[0][0], f"https://api.notion.com/v1/pages/{FIXTURE_UUID}")
        self.assertEqual(self_req_urls[0][1], "GET")
        self.assertEqual(self_req_urls[0][2], self.mod.API_VERSION)

    def test_children_and_query_pagination_bounds(self):
        self.write_token()
        calls = []

        def fake_api(method, path, body=None, token=None):
            calls.append((method, path, body))
            if len(calls) == 1:
                return {"results": [{"id": "b1"}], "has_more": True, "next_cursor": "cur-2"}
            return {"results": [{"id": "b2"}], "has_more": True, "next_cursor": "cur-3"}

        with patch.object(self.mod, "api", side_effect=fake_api):
            out = self.mod.list_children(FIXTURE_UUID, page_size=1, max_pages=2)
        self.assertEqual([r["id"] for r in out["results"]], ["b1", "b2"])
        self.assertEqual(out["pages_fetched"], 2)
        self.assertTrue(out["has_more"])
        self.assertEqual(out["next_cursor"], "cur-3")
        self.assertIn("start_cursor=cur-2", calls[1][1])

        qcalls = []

        def fake_query(method, path, body=None, token=None):
            qcalls.append((method, path, body))
            return {"results": [{"id": "row-1"}], "has_more": False, "next_cursor": None}

        with patch.object(self.mod, "api", side_effect=fake_query):
            qout = self.mod.query_collection(
                FIXTURE_UUID,
                kind="data-source",
                filter_obj={"property": "Status", "select": {"equals": "Open"}},
                sorts_list=[{"timestamp": "last_edited_time", "direction": "descending"}],
            )
        self.assertEqual(qcalls[0][0], "POST")
        self.assertEqual(qcalls[0][1], f"data_sources/{FIXTURE_UUID}/query")
        self.assertEqual(qout["count"], 1)
        self.assertFalse(qout["has_more"])

    def test_read_only_cli_surface(self):
        parser = self.mod.build_parser()
        subparsers_action = next(a for a in parser._actions if isinstance(a, self.mod.argparse._SubParsersAction))
        self.assertEqual(set(subparsers_action.choices.keys()), {"setup", "get", "children", "query"})
        with self.assertRaises(self.mod.Failure) as ctx:
            self.mod.api("PATCH", "pages/" + FIXTURE_UUID, body={"in_trash": True}, token="t")
        self.assertEqual(ctx.exception.code, "read_only_violation")


if __name__ == "__main__":
    unittest.main()
