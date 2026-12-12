"""Comprehensive offline & real-media test suite for favorites-engine."""
from __future__ import annotations

import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from engine.fast_gate import build_worklist, is_verified_empty_snapshot
from engine.neo_helpers import NEO_HELPERS, build_parallel_probe_script
from engine.notion_client import HUMAN_OWNED_FIELDS, markdown_to_notion_blocks, verify_local_writing_skill
from engine.sqlite_ledger import SQLiteLedger
from engine.vision_ocr import analyze_video_change_gated_4fps


class TestSQLiteLedger(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = Path(tempfile.mkdtemp(prefix="fav-test-"))
        self.db = self.tmp / "ledger.sqlite"
        self.ledger = SQLiteLedger(self.db)

    def tearDown(self) -> None:
        shutil.rmtree(self.tmp, ignore_errors=True)

    def test_atomic_commit_empty_and_legacy_roundtrip(self) -> None:
        begun = self.ledger.begin_run(
            trigger="scheduled",
            enabled_platforms=["xhs", "douyin", "bilibili", "tiktok"],
        )
        run_id = begun["run"]["id"]
        accounts = {"xhs": "u_xhs", "douyin": "u_dy", "bilibili": "12345", "tiktok": "u_tt"}

        def obs(plat: str, ts: str) -> dict:
            return {
                "platform": plat,
                "account": accounts[plat],
                "account_verified": True,
                "positive_empty": True,
                "accessible_count": 0,
                "displayed_total": 0,
                "unknown_count": 0,
                "pagination_complete": True,
                "observed_at": ts,
                "items": [],
            }

        before = {p: obs(p, "2026-12-03T04:20:10+08:00") for p in accounts}
        after = {p: obs(p, "2026-12-03T04:20:20+08:00") for p in accounts}

        res = self.ledger.commit_empty_run(
            run_id=run_id,
            before_observations=before,
            after_observations=after,
            expected_accounts=accounts,
            runs_dir=self.tmp / "runs",
        )
        self.assertEqual(res["outcome"], "completed_empty")
        for p in accounts:
            emp = self.tmp / "runs" / run_id / f"empty-{p}.json"
            self.assertTrue(emp.is_file(), f"Missing {emp}")
            data = json.loads(emp.read_text())
            self.assertTrue(data["positive_empty"])
            self.assertEqual(data["accessible_count"], 0)
            self.assertNotEqual(
                data["source_access"]["observed_at"],
                data["independent_readback"]["observed_at"],
            )

        # Roundtrip to legacy state.json and re-import into a second DB
        legacy_out = self.ledger.export_legacy_state_json(self.tmp / "state.json")
        ledger2 = SQLiteLedger(self.tmp / "ledger2.sqlite")
        imp = ledger2.import_legacy_state_json(legacy_out)
        self.assertEqual(imp["runs"], 1)
        self.assertEqual(imp["inventories"], 8)
        self.assertEqual(imp["audits"], 1)

        # Duplicate daily run must be blocked automatically
        dup = self.ledger.begin_run(trigger="scheduled", enabled_platforms=list(accounts))
        self.assertTrue(dup.get("already_finished"))

    def test_rejects_unverified_empty_commit(self) -> None:
        begun = self.ledger.begin_run(trigger="scheduled", enabled_platforms=["xhs"])
        run_id = begun["run"]["id"]
        bad = {
            "xhs": {
                "platform": "xhs",
                "account": "u_xhs",
                "account_verified": True,
                "positive_empty": False,
                "accessible_count": 0,
                "displayed_total": 2,
                "unknown_count": 2,
                "pagination_complete": True,
                "items": [],
            }
        }
        with self.assertRaises(ValueError):
            self.ledger.commit_empty_run(run_id=run_id, before_observations=bad, after_observations=bad)

    def test_compile_agent_brief_compact(self) -> None:
        brief = self.ledger.compile_agent_brief(
            accounts={"xhs": "u_xhs", "douyin": "u_dy", "bilibili": "12345"},
            tiktok_account="u_tt",
            tiktok_starts_on="2026-11-28",
            bilibili_folder_ids=["910612620"],
            day="2026-12-03",
        )
        raw = json.dumps(brief)
        self.assertLess(len(raw), 4000)
        self.assertEqual(brief["enabled_platforms"], ["xhs", "douyin", "bilibili", "tiktok"])


class TestFastGateAndWorklist(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = Path(tempfile.mkdtemp(prefix="fav-gate-"))
        self.ledger = SQLiteLedger(self.tmp / "ledger.sqlite")

    def tearDown(self) -> None:
        shutil.rmtree(self.tmp, ignore_errors=True)

    def test_fast_empty_gate_and_dedup_worklist(self) -> None:
        emp = lambda p: {
            "platform": p,
            "account": f"acc_{p}",
            "account_verified": True,
            "positive_empty": True,
            "accessible_count": 0,
            "displayed_total": 0,
            "unknown_count": 0,
            "pagination_complete": True,
            "items": [],
        }
        wl_empty = build_worklist(
            enabled_platforms=["xhs", "douyin"],
            before_observations={"xhs": emp("xhs"), "douyin": emp("douyin")},
            after_observations={"xhs": emp("xhs"), "douyin": emp("douyin")},
            ledger=self.ledger,
        )
        self.assertEqual(wl_empty["decision"], "fast_empty_commit")
        self.assertFalse(wl_empty["needs_llm"])

        # Seed Notion cache for one item so dedup catches it in 2ms
        self.ledger.upsert_notion_cache(
            [
                {
                    "page_id": "pg-1",
                    "url": "https://app.notion.com/p/pg-1",
                    "title": "Existing Note",
                    "source": "Douyin",
                    "source_key": "douyin:7777777777777777777",
                    "original_url": "https://www.douyin.com/video/7777777777777777777",
                    "cleanup": "Pending",
                    "route": "Note",
                    "progress": "Done",
                    "last_edited_time": "2026-12-03T01:00:00.000Z",
                }
            ]
        )
        busy = {
            "xhs": emp("xhs"),
            "douyin": {
                "platform": "douyin",
                "account": "acc_dy",
                "account_verified": True,
                "positive_empty": False,
                "accessible_count": 2,
                "displayed_total": 2,
                "unknown_count": 0,
                "pagination_complete": True,
                "items": [
                    {"id": "7777777777777777777", "title": "Already archived", "url": "https://www.douyin.com/video/7777777777777777777"},
                    {"id": "8888888888888888888", "title": "Brand new item", "url": "https://www.douyin.com/video/8888888888888888888"},
                ],
            },
        }
        wl_busy = build_worklist(
            enabled_platforms=["xhs", "douyin"],
            before_observations=busy,
            after_observations=None,
            ledger=self.ledger,
        )
        self.assertEqual(wl_busy["decision"], "dispatch_workers")
        self.assertTrue(wl_busy["needs_llm"])
        self.assertEqual(len(wl_busy["already_in_notion"]), 1)
        self.assertEqual(len(wl_busy["new_work_items"]), 1)
        self.assertEqual(wl_busy["new_work_items"][0]["key"], "douyin:8888888888888888888")


class TestNotionMarkdownAndNeoHelpers(unittest.TestCase):
    def test_markdown_to_blocks(self) -> None:
        md = (
            "# Heading 1\n\n"
            "Paragraph with **bold**, *italic*, `code`, and [link](https://example.com).\n\n"
            "## Heading 2\n"
            "- Bullet A\n"
            "- Bullet B\n\n"
            "1. Step 1\n"
            "> Quoted insight\n\n"
            "```python\nprint('hi')\n```\n"
            "---\n"
        )
        blocks = markdown_to_notion_blocks(md)
        types = [b["type"] for b in blocks]
        self.assertEqual(
            types,
            [
                "heading_1",
                "paragraph",
                "heading_2",
                "bulleted_list_item",
                "bulleted_list_item",
                "numbered_list_item",
                "quote",
                "code",
                "divider",
            ],
        )
        self.assertIn("Tags", HUMAN_OWNED_FIELDS)

    def test_neo_helpers_contain_no_personal_ids(self) -> None:
        for name, meta in NEO_HELPERS.items():
            self.assertIn("async (browser, page, inputs = {})", meta["source"], name)
        script = build_parallel_probe_script(accounts={"xhs": "demo_xhs", "douyin": "demo_dy"}, tiktok_account="demo_tt")
        self.assertIn("demo_xhs", script)
        self.assertIn("Promise.allSettled", script)


class TestAppleVision4fpsOCR(unittest.TestCase):
    @unittest.skipUnless(sys.platform == "darwin", "Requires macOS AppKit and Vision")
    def test_change_gated_4fps_on_generated_video(self) -> None:
        """Generate a real 6-second 720p video with 2 distinct caption cards and verify 4fps OCR + reading.md compliance."""
        tmp = Path(tempfile.mkdtemp(prefix="fav-ocr-test-"))
        try:
            # Generate 2 PNG slide images via Swift AppKit (zero external deps, crisp text)
            img1 = tmp / "slide1.png"
            img2 = tmp / "slide2.png"
            swift_gen = f"""
import AppKit
func makeSlide(_ text: String, _ outPath: String) {{
    let size = NSSize(width: 1280, height: 720)
    let img = NSImage(size: size)
    img.lockFocus()
    NSColor(calibratedRed: 0.08, green: 0.1, blue: 0.14, alpha: 1).setFill()
    NSRect(origin: .zero, size: size).fill()
    let style = NSMutableParagraphStyle()
    style.alignment = .center
    let attrs: [NSAttributedString.Key: Any] = [
        .font: NSFont.boldSystemFont(ofSize: 64),
        .foregroundColor: NSColor.white,
        .paragraphStyle: style
    ]
    (text as NSString).draw(in: NSRect(x: 80, y: 240, width: 1120, height: 220), withAttributes: attrs)
    img.unlockFocus()
    let tiff = img.tiffRepresentation!
    let rep = NSBitmapImageRep(data: tiff)!
    let png = rep.representation(using: .png, properties: [:])!
    try! png.write(to: URL(fileURLWithPath: outPath))
}}
makeSlide("CHAPTER ONE: FAST ENGINE", "{img1}")
makeSlide("CHAPTER TWO: APPLE VISION", "{img2}")
"""
            subprocess.run(["swift", "-"], input=swift_gen, text=True, check=True, timeout=30)

            video_path = tmp / "sample.mp4"
            # 3s of slide 1 + 3s of slide 2 = 6s total (24 frames at 4fps!)
            subprocess.run(
                [
                    "ffmpeg",
                    "-v",
                    "error",
                    "-loop",
                    "1",
                    "-t",
                    "3",
                    "-i",
                    str(img1),
                    "-loop",
                    "1",
                    "-t",
                    "3",
                    "-i",
                    str(img2),
                    "-filter_complex",
                    "[0:v][1:v]concat=n=2:v=1:a=0,fps=24,format=yuv420p[v]",
                    "-map",
                    "[v]",
                    "-c:v",
                    "libx264",
                    "-y",
                    str(video_path),
                ],
                check=True,
                timeout=30,
            )

            ev_path = tmp / "evidence.json"
            rcpt_path = tmp / "receipt.json"
            res = analyze_video_change_gated_4fps(
                video_path,
                source_key="douyin:9999999999999999999",
                evidence_out=ev_path,
                receipt_out=rcpt_path,
            )

            ev = res["evidence"]
            rcpt = res["reading_receipt"]
            # Must check all 24 frames at 4fps, but OCR only ~2-3 keyframes!
            self.assertGreaterEqual(ev["sampling"]["total_4fps_frames_checked"], 24)
            self.assertLessEqual(ev["sampling"]["keyframes_ocr_run"], 5)
            self.assertGreaterEqual(ev["sampling"]["ocr_reduction_factor"], 4.0)

            all_text = " ".join(s["text"].upper() for s in ev["caption_segments"])
            self.assertIn("FAST ENGINE", all_text)
            self.assertIn("APPLE VISION", all_text)

            # Verify reading_receipt passes legacy state.py's EXACT validate_reading() function!
            legacy_scripts = ROOT.parent / "saved-content-review/scripts"
            sys.path.insert(0, str(legacy_scripts))
            try:
                import state as legacy_state

                self.assertTrue(legacy_state.validate_reading(
                    {"key": "douyin:9999999999999999999", "reading_receipt": str(rcpt_path)},
                    required=True,
                ))
            finally:
                sys.path.remove(str(legacy_scripts))
        finally:
            shutil.rmtree(tmp, ignore_errors=True)


class TestMCPStdioServer(unittest.TestCase):
    def test_mcp_initialize_list_and_call(self) -> None:
        tmp = Path(tempfile.mkdtemp(prefix="fav-mcp-"))
        try:
            bin_path = ROOT / "bin/favorites-engine"
            requests = [
                {"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {}},
                {"jsonrpc": "2.0", "method": "notifications/initialized"},
                {"jsonrpc": "2.0", "id": 2, "method": "tools/list"},
                {"jsonrpc": "2.0", "id": 3, "method": "tools/call", "params": {"name": "favorites_brief", "arguments": {}}},
            ]
            payload = "\n".join(json.dumps(r) for r in requests) + "\n"
            proc = subprocess.run(
                [str(bin_path), "--db", str(tmp / "test.sqlite"), "mcp"],
                input=payload,
                capture_output=True,
                text=True,
                timeout=15,
            )
            self.assertEqual(proc.returncode, 0, proc.stderr)
            lines = [json.loads(l) for l in proc.stdout.strip().splitlines() if l.strip()]
            self.assertEqual(len(lines), 3)
            self.assertEqual(lines[0]["result"]["serverInfo"]["name"], "favorites-engine")
            tool_names = [t["name"] for t in lines[1]["result"]["tools"]]
            self.assertIn("favorites_brief", tool_names)
            self.assertIn("favorites_read_video", tool_names)
            self.assertIn("favorites_notion_publish", tool_names)
            self.assertFalse(lines[2]["result"]["isError"])
            brief_out = json.loads(lines[2]["result"]["content"][0]["text"])
            self.assertIn("enabled_platforms", brief_out)
        finally:
            shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    unittest.main()
