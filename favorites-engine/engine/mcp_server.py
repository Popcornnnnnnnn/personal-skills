"""Zero-dependency stdio MCP server exposing Favorites Engine tools to Antigravity, Codex, and Claude Code."""
from __future__ import annotations

import json
from pathlib import Path
import sys
from typing import Any
from zoneinfo import ZoneInfo

from . import __version__
from .config import load_config
from .fast_gate import build_worklist, probe_bilibili_cli
from .micro_capture import run_micro_probe
from .neo_helpers import build_parallel_probe_script
from .notion_client import NotionRestClient, verify_local_writing_skill
from .sqlite_ledger import SQLiteLedger
from .vision_ocr import analyze_video_change_gated_4fps

PROTOCOL_VERSION = "2024-11-05"

TOOLS = [
    {
        "name": "favorites_brief",
        "description": "Return a ~2 KB compiled runtime brief (active scope, accounts, holds, pending items, Notion dedup cache watermark) so the agent can act on turn 1 without reading 60 KB of skill docs.",
        "inputSchema": {
            "type": "object",
            "properties": {"date": {"type": "string", "description": "Optional YYYY-MM-DD override."}},
        },
    },
    {
        "name": "favorites_probe_bilibili",
        "description": "Deterministically probe scoped Bilibili favorite folders via authenticated bili CLI in <1s.",
        "inputSchema": {"type": "object", "properties": {}},
    },
    {
        "name": "favorites_neo_probe_script",
        "description": "Generate a ready-to-run parallel BrowserOS neo `run` script for XHS, Douyin, and TikTok favorites (optionally registering Saved Helpers in Neo).",
        "inputSchema": {
            "type": "object",
            "properties": {
                "save_helpers": {"type": "boolean", "default": False},
                "close_tabs": {"type": "boolean", "default": True},
            },
        },
    },
    {
        "name": "favorites_plan_worklist",
        "description": "Evaluate before/after platform probe JSONs against the SQLite ledger and 2ms Notion dedup cache, returning either a zero-LLM fast_empty_commit decision or a parallel Map-Reduce worklist.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "before": {"type": "object", "description": "Map of platform -> before observation object."},
                "after": {"type": "object", "description": "Optional map of platform -> after observation object."},
            },
            "required": ["before"],
        },
    },
    {
        "name": "favorites_commit_empty",
        "description": "Atomically verify and commit a zero-item run (SQLite WAL + empty-PLATFORM.json + SHA-256 hashes + report.md + audit + finish) in one call.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "before": {"type": "object"},
                "after": {"type": "object"},
                "trigger": {"type": "string", "enum": ["scheduled", "manual"], "default": "scheduled"},
                "allow_duplicate_day": {"type": "boolean", "default": False},
            },
            "required": ["before", "after"],
        },
    },
    {
        "name": "favorites_read_video",
        "description": "Run change-gated 4fps ffmpeg + on-device macOS Apple Vision Neural Engine OCR + audio carrier analysis on a local video, emitting a reading.md-compliant reading_receipt.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "video_path": {"type": "string"},
                "source_key": {"type": "string", "default": "video:sample"},
                "fps": {"type": "number", "default": 4.0},
                "diff_threshold": {"type": "number", "default": 3.2},
                "audio_kind": {"type": "string", "enum": ["none", "music_only", "speech"]},
                "evidence_out": {"type": "string"},
                "receipt_out": {"type": "string"},
            },
            "required": ["video_path"],
        },
    },
    {
        "name": "favorites_notion_sync_cache",
        "description": "Incrementally sync Notion Reading Inbox metadata into local SQLite using last_edited_time watermark for ~2ms dedup lookups.",
        "inputSchema": {
            "type": "object",
            "properties": {"full": {"type": "boolean", "default": False}},
        },
    },
    {
        "name": "favorites_notion_publish",
        "description": "Publish a complete Markdown knowledge article directly to Notion Reading Inbox via REST API with automatic GET readback verification (supports dry_run).",
        "inputSchema": {
            "type": "object",
            "properties": {
                "title": {"type": "string"},
                "markdown_body": {"type": "string"},
                "source": {"type": "string"},
                "source_key": {"type": "string"},
                "original_url": {"type": "string"},
                "agent": {"type": "string"},
                "route": {"type": "string", "default": "Note"},
                "cleanup": {"type": "string", "default": "Pending"},
                "summary": {"type": "string", "default": ""},
                "why": {"type": "string", "default": ""},
                "dry_run": {"type": "boolean", "default": False},
            },
            "required": ["title", "markdown_body", "source", "source_key", "original_url", "agent"],
        },
    },
    {
        "name": "favorites_micro_probe",
        "description": "Fast (~1s) awake-time probe checking Bilibili CLI, pending ledger backlog, Notion cache watermark, and macOS HID idle time.",
        "inputSchema": {
            "type": "object",
            "properties": {"notify": {"type": "boolean", "default": False}},
        },
    },
]


def _dispatch_tool(
    name: str,
    arguments: dict[str, Any],
    *,
    state_root: str | None = None,
    db_path: str | None = None,
    config_path: str | None = None,
) -> Any:
    cfg = load_config(state_root=state_root, config_path=config_path)
    resolved_db = Path(db_path).expanduser() if db_path else cfg.db_path
    tz = ZoneInfo(cfg.timezone)
    ledger = SQLiteLedger(resolved_db, tz=tz)

    if name == "favorites_brief":
        return ledger.compile_agent_brief(
            accounts=cfg.accounts,
            tiktok_account=cfg.tiktok_account,
            tiktok_starts_on=cfg.tiktok_starts_on,
            bilibili_folder_ids=cfg.bilibili_folder_ids,
            day=arguments.get("date"),
        )
    if name == "favorites_probe_bilibili":
        return probe_bilibili_cli(
            cfg.bilibili_folder_ids,
            expected_account=cfg.accounts.get("bilibili", ""),
            tz=tz,
        )
    if name == "favorites_neo_probe_script":
        return {
            "script": build_parallel_probe_script(
                accounts=cfg.accounts,
                tiktok_account=cfg.tiktok_account,
                close_tabs=bool(arguments.get("close_tabs", True)),
                save_helpers=bool(arguments.get("save_helpers", False)),
            )
        }
    if name == "favorites_plan_worklist":
        brief = ledger.compile_agent_brief(
            accounts=cfg.accounts,
            tiktok_account=cfg.tiktok_account,
            tiktok_starts_on=cfg.tiktok_starts_on,
            bilibili_folder_ids=cfg.bilibili_folder_ids,
        )
        return build_worklist(
            enabled_platforms=brief["enabled_platforms"],
            before_observations=arguments["before"],
            after_observations=arguments.get("after"),
            ledger=ledger,
            config=cfg,
        )
    if name == "favorites_commit_empty":
        brief = ledger.compile_agent_brief(
            accounts=cfg.accounts,
            tiktok_account=cfg.tiktok_account,
            tiktok_starts_on=cfg.tiktok_starts_on,
            bilibili_folder_ids=cfg.bilibili_folder_ids,
        )
        begun = ledger.begin_run(
            trigger=arguments.get("trigger", "scheduled"),
            enabled_platforms=brief["enabled_platforms"],
            allow_duplicate_day=bool(arguments.get("allow_duplicate_day", False)),
        )
        if begun.get("already_finished"):
            return begun
        return ledger.commit_empty_run(
            run_id=begun["run"]["id"],
            before_observations=arguments["before"],
            after_observations=arguments["after"],
            expected_accounts=brief["scope"]["accounts"],
            runs_dir=resolved_db.parent / "runs",
        )
    if name == "favorites_read_video":
        return analyze_video_change_gated_4fps(
            arguments["video_path"],
            source_key=arguments.get("source_key", "video:sample"),
            fps=float(arguments.get("fps", 4.0)),
            diff_threshold=float(arguments.get("diff_threshold", 3.2)),
            audio_kind_override=arguments.get("audio_kind"),
            evidence_out=arguments.get("evidence_out"),
            receipt_out=arguments.get("receipt_out"),
        )
    if name == "favorites_notion_sync_cache":
        if not cfg.reading_inbox_db_id:
            raise ValueError("Reading Inbox database ID is not configured.")
        client = NotionRestClient(cfg.load_notion_token(), cfg.reading_inbox_db_id, tz=tz)
        return client.sync_dedup_cache(ledger, full=bool(arguments.get("full", False)))
    if name == "favorites_notion_publish":
        if not cfg.reading_inbox_db_id:
            raise ValueError("Reading Inbox database ID is not configured.")
        client = NotionRestClient(cfg.load_notion_token(), cfg.reading_inbox_db_id, tz=tz)
        return client.publish_article(
            title=arguments["title"],
            markdown_body=arguments["markdown_body"],
            source=arguments["source"],
            source_key=arguments["source_key"],
            original_url=arguments["original_url"],
            agent=arguments["agent"],
            route=arguments.get("route", "Note"),
            cleanup=arguments.get("cleanup", "Pending"),
            summary=arguments.get("summary", ""),
            why=arguments.get("why", ""),
            ledger=ledger,
            dry_run=bool(arguments.get("dry_run", False)),
        )
    if name == "favorites_micro_probe":
        return run_micro_probe(cfg, ledger, notify=bool(arguments.get("notify", False)))

    raise ValueError(f"Unknown tool: {name}")


def _write_msg(msg: dict[str, Any]) -> None:
    sys.stdout.write(json.dumps(msg, ensure_ascii=False) + "\n")
    sys.stdout.flush()


def run_stdio_server(
    *,
    state_root: str | None = None,
    db_path: str | None = None,
    config_path: str | None = None,
) -> None:
    for raw_line in sys.stdin:
        line = raw_line.strip()
        if not line:
            continue
        try:
            req = json.loads(line)
        except json.JSONDecodeError as exc:
            _write_msg({"jsonrpc": "2.0", "id": None, "error": {"code": -32700, "message": str(exc)}})
            continue

        req_id = req.get("id")
        method = req.get("method", "")
        params = req.get("params") or {}

        if method == "notifications/initialized":
            continue
        if method == "initialize":
            _write_msg(
                {
                    "jsonrpc": "2.0",
                    "id": req_id,
                    "result": {
                        "protocolVersion": PROTOCOL_VERSION,
                        "capabilities": {"tools": {}},
                        "serverInfo": {"name": "favorites-engine", "version": __version__},
                    },
                }
            )
            continue
        if method == "ping":
            _write_msg({"jsonrpc": "2.0", "id": req_id, "result": {}})
            continue
        if method == "tools/list":
            _write_msg({"jsonrpc": "2.0", "id": req_id, "result": {"tools": TOOLS}})
            continue
        if method == "tools/call":
            tool_name = params.get("name", "")
            tool_args = params.get("arguments") or {}
            try:
                out = _dispatch_tool(
                    tool_name,
                    tool_args,
                    state_root=state_root,
                    db_path=db_path,
                    config_path=config_path,
                )
                _write_msg(
                    {
                        "jsonrpc": "2.0",
                        "id": req_id,
                        "result": {
                            "content": [{"type": "text", "text": json.dumps(out, ensure_ascii=False, indent=2)}],
                            "isError": False,
                        },
                    }
                )
            except Exception as exc:
                _write_msg(
                    {
                        "jsonrpc": "2.0",
                        "id": req_id,
                        "result": {
                            "content": [{"type": "text", "text": f"Error: {exc}"}],
                            "isError": True,
                        },
                    }
                )
            continue

        if req_id is not None:
            _write_msg(
                {
                    "jsonrpc": "2.0",
                    "id": req_id,
                    "error": {"code": -32601, "message": f"Method not found: {method}"},
                }
            )
