"""Unified CLI for favorites-engine."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys
from typing import Any
from zoneinfo import ZoneInfo

from .config import load_config
from .fast_gate import build_worklist, probe_bilibili_cli
from .micro_capture import run_micro_probe
from .neo_helpers import NEO_HELPERS, build_parallel_probe_script
from .notion_client import NotionRestClient, verify_local_writing_skill
from .sqlite_ledger import SQLiteLedger
from .vision_ocr import analyze_video_change_gated_4fps


def _print_json(obj: Any) -> None:
    print(json.dumps(obj, ensure_ascii=False, indent=2))


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="favorites-engine",
        description="High-speed deterministic engine for Daily Favorites Processing.",
    )
    parser.add_argument("--state-root", help="Override state directory (default: ~/Library/Application Support/saved-content-review)")
    parser.add_argument("--db", help="Override SQLite ledger path (default: <state-root>/ledger.sqlite)")
    parser.add_argument("--config", help="Optional path to custom favorites-engine config.json")

    sub = parser.add_subparsers(dest="cmd", required=True)

    # 1. import-legacy
    p_imp = sub.add_parser("import-legacy", help="Import legacy state.json into SQLite WAL ledger")
    p_imp.add_argument("--from", dest="src", help="Path to state.json (default: <state-root>/state.json)")

    # 2. export-legacy
    p_exp = sub.add_parser("export-legacy", help="Export SQLite WAL ledger back to state.json")
    p_exp.add_argument("--to", dest="dst", required=True, help="Destination state.json path")

    # 3. stats
    sub.add_parser("stats", help="Print SQLite ledger and cache statistics")

    # 4. brief
    p_brief = sub.add_parser("brief", help="Emit ~2 KB compiled runtime brief for an agent")
    p_brief.add_argument("--date", help="Override YYYY-MM-DD date")

    # 5. probe-bili
    sub.add_parser("probe-bili", help="Probe scoped Bilibili folders via authenticated bili CLI")

    # 6. neo-script
    p_neo = sub.add_parser("neo-script", help="Print ready-to-run BrowserOS neo parallel probe script")
    p_neo.add_argument("--save-helpers", action="store_true", help="Also save versioned helpers into BrowserOS neo")
    p_neo.add_argument("--keep-tabs", action="store_true", help="Leave opened tabs open instead of closing")
    p_neo.add_argument("--list-helpers", action="store_true", help="List built-in helper names & hosts as JSON")

    # 7. plan-worklist
    p_wl = sub.add_parser("plan-worklist", help="Evaluate before/after probe JSONs into fast-empty or parallel worklist")
    p_wl.add_argument("--before", required=True, help="JSON file mapping platform -> before observation")
    p_wl.add_argument("--after", help="Optional JSON file mapping platform -> after observation")

    # 8. commit-empty
    p_ce = sub.add_parser("commit-empty", help="Atomically begin & commit a verified-empty run")
    p_ce.add_argument("--before", required=True, help="JSON file mapping platform -> before observation")
    p_ce.add_argument("--after", required=True, help="JSON file mapping platform -> after observation")
    p_ce.add_argument("--trigger", default="scheduled", choices=["scheduled", "manual"])
    p_ce.add_argument("--allow-duplicate-day", action="store_true")

    # 9. notion-sync
    p_ns = sub.add_parser("notion-sync", help="Incrementally sync Notion Reading Inbox into local SQLite dedup cache")
    p_ns.add_argument("--full", action="store_true", help="Force full resync ignoring watermark")

    # 10. notion-lookup
    p_nl = sub.add_parser("notion-lookup", help="Instant (~2ms) local SQLite dedup lookup")
    p_nl.add_argument("--source-key")
    p_nl.add_argument("--original-url")

    # 11. notion-publish
    p_np = sub.add_parser("notion-publish", help="Publish a Markdown article directly via Notion REST API + readback")
    p_np.add_argument("--title", required=True)
    p_np.add_argument("--markdown-file", required=True)
    p_np.add_argument("--source", required=True)
    p_np.add_argument("--source-key", required=True)
    p_np.add_argument("--original-url", required=True)
    p_np.add_argument("--agent", required=True)
    p_np.add_argument("--route", default="Note")
    p_np.add_argument("--cleanup", default="Pending")
    p_np.add_argument("--summary", default="")
    p_np.add_argument("--why", default="")
    p_np.add_argument("--dry-run", action="store_true")

    # 12. read-video
    p_rv = sub.add_parser("read-video", help="Change-gated 4fps ffmpeg + Apple Vision Neural Engine OCR + audio analysis")
    p_rv.add_argument("video", help="Path to local video file")
    p_rv.add_argument("--source-key", default="video:sample")
    p_rv.add_argument("--fps", type=float, default=4.0)
    p_rv.add_argument("--threshold", type=float, default=3.2)
    p_rv.add_argument("--audio-kind", choices=["none", "music_only", "speech"])
    p_rv.add_argument("--evidence-out")
    p_rv.add_argument("--receipt-out")

    # 13. micro-probe
    p_mp = sub.add_parser("micro-probe", help="Fast awake-time probe (Bilibili CLI + ledger backlog + macOS idle)")
    p_mp.add_argument("--notify", action="store_true")

    # 14. mcp
    sub.add_parser("mcp", help="Run the Favorites Engine stdio MCP server")

    # 15. skill-check
    sub.add_parser("skill-check", help="Verify local canonical notion-writing skill availability")

    args = parser.parse_args(argv)
    if args.cmd == "mcp":
        from .mcp_server import run_stdio_server

        run_stdio_server(state_root=args.state_root, db_path=args.db, config_path=args.config)
        return 0

    cfg = load_config(state_root=args.state_root, config_path=args.config)
    db_path = Path(args.db).expanduser() if args.db else cfg.db_path
    tz = ZoneInfo(cfg.timezone)
    ledger = SQLiteLedger(db_path, tz=tz)

    if args.cmd == "import-legacy":
        src = Path(args.src).expanduser() if args.src else (cfg.state_root / "state.json")
        _print_json(ledger.import_legacy_state_json(src))
    elif args.cmd == "export-legacy":
        out = ledger.export_legacy_state_json(args.dst)
        _print_json({"exported": str(out), "bytes": out.stat().st_size})
    elif args.cmd == "stats":
        _print_json(ledger.stats())
    elif args.cmd == "brief":
        _print_json(
            ledger.compile_agent_brief(
                accounts=cfg.accounts,
                tiktok_account=cfg.tiktok_account,
                tiktok_starts_on=cfg.tiktok_starts_on,
                bilibili_folder_ids=cfg.bilibili_folder_ids,
                day=args.date,
            )
        )
    elif args.cmd == "probe-bili":
        _print_json(
            probe_bilibili_cli(
                cfg.bilibili_folder_ids,
                expected_account=cfg.accounts.get("bilibili", ""),
                tz=tz,
            )
        )
    elif args.cmd == "neo-script":
        if args.list_helpers:
            _print_json({k: {"host": v["host"], "description": v["description"]} for k, v in NEO_HELPERS.items()})
        else:
            print(
                build_parallel_probe_script(
                    accounts=cfg.accounts,
                    tiktok_account=cfg.tiktok_account,
                    close_tabs=not args.keep_tabs,
                    save_helpers=args.save_helpers,
                )
            )
    elif args.cmd == "plan-worklist":
        before = json.loads(Path(args.before).read_text(encoding="utf-8"))
        after = json.loads(Path(args.after).read_text(encoding="utf-8")) if args.after else None
        brief = ledger.compile_agent_brief(
            accounts=cfg.accounts,
            tiktok_account=cfg.tiktok_account,
            tiktok_starts_on=cfg.tiktok_starts_on,
            bilibili_folder_ids=cfg.bilibili_folder_ids,
        )
        _print_json(
            build_worklist(
                enabled_platforms=brief["enabled_platforms"],
                before_observations=before,
                after_observations=after,
                ledger=ledger,
                config=cfg,
            )
        )
    elif args.cmd == "commit-empty":
        before = json.loads(Path(args.before).read_text(encoding="utf-8"))
        after = json.loads(Path(args.after).read_text(encoding="utf-8"))
        brief = ledger.compile_agent_brief(
            accounts=cfg.accounts,
            tiktok_account=cfg.tiktok_account,
            tiktok_starts_on=cfg.tiktok_starts_on,
            bilibili_folder_ids=cfg.bilibili_folder_ids,
        )
        begun = ledger.begin_run(
            trigger=args.trigger,
            enabled_platforms=brief["enabled_platforms"],
            allow_duplicate_day=args.allow_duplicate_day,
        )
        if begun.get("already_finished"):
            _print_json(begun)
            return 0
        run_id = begun["run"]["id"]
        res = ledger.commit_empty_run(
            run_id=run_id,
            before_observations=before,
            after_observations=after,
            expected_accounts=brief["scope"]["accounts"],
            runs_dir=db_path.parent / "runs",
        )
        _print_json(res)
    elif args.cmd == "notion-sync":
        if not cfg.reading_inbox_db_id:
            raise SystemExit("Reading Inbox database ID is not configured.")
        client = NotionRestClient(cfg.load_notion_token(), cfg.reading_inbox_db_id, tz=tz)
        _print_json(client.sync_dedup_cache(ledger, full=args.full))
    elif args.cmd == "notion-lookup":
        hit = ledger.find_cached_notion_page(source_key=args.source_key, original_url=args.original_url)
        _print_json({"found": hit is not None, "page": hit})
    elif args.cmd == "notion-publish":
        if not cfg.reading_inbox_db_id:
            raise SystemExit("Reading Inbox database ID is not configured.")
        client = NotionRestClient(cfg.load_notion_token(), cfg.reading_inbox_db_id, tz=tz)
        md = Path(args.markdown_file).read_text(encoding="utf-8")
        _print_json(
            client.publish_article(
                title=args.title,
                markdown_body=md,
                source=args.source,
                source_key=args.source_key,
                original_url=args.original_url,
                agent=args.agent,
                route=args.route,
                cleanup=args.cleanup,
                summary=args.summary,
                why=args.why,
                ledger=ledger,
                dry_run=args.dry_run,
            )
        )
    elif args.cmd == "read-video":
        res = analyze_video_change_gated_4fps(
            args.video,
            source_key=args.source_key,
            fps=args.fps,
            diff_threshold=args.threshold,
            audio_kind_override=args.audio_kind,
            evidence_out=args.evidence_out,
            receipt_out=args.receipt_out,
        )
        _print_json(res)
    elif args.cmd == "micro-probe":
        _print_json(run_micro_probe(cfg, ledger, notify=args.notify))
    elif args.cmd == "skill-check":
        _print_json(verify_local_writing_skill())

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
