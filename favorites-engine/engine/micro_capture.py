"""Awake-time micro-capture helper & macOS idle/hotkey integration.

Provides a lightweight local pre-check that runs while the Mac is already awake
(e.g. via Raycast Script Command, macOS Shortcut, or manual CLI) — avoiding
fragile 03:50 Amphetamine wakeups while keeping 04:20 as the quiet safety sweep.
"""
from __future__ import annotations

from datetime import datetime
import json
import re
import subprocess
from typing import Any
from zoneinfo import ZoneInfo

from .config import EngineConfig
from .fast_gate import probe_bilibili_cli
from .sqlite_ledger import SQLiteLedger

TZ_DEFAULT = ZoneInfo("Asia/Shanghai")


def get_macos_idle_seconds() -> float | None:
    """Return macOS HID idle time in seconds via ioreg (read-only, zero permissions needed)."""
    try:
        proc = subprocess.run(
            ["ioreg", "-c", "IOHIDSystem"],
            capture_output=True,
            text=True,
            timeout=5,
        )
        m = re.search(r'"HIDIdleTime"\s*=\s*(\d+)', proc.stdout)
        if m:
            return round(int(m.group(1)) / 1_000_000_000.0, 1)
    except (OSError, subprocess.SubprocessError):
        pass
    return None


def send_macos_notification(title: str, subtitle: str, message: str) -> bool:
    """Best-effort local macOS notification via osascript."""
    try:
        t = title.replace('"', '\\"')
        s = subtitle.replace('"', '\\"')
        m = message.replace('"', '\\"')
        proc = subprocess.run(
            ["osascript", "-e", f'display notification "{m}" with title "{t}" subtitle "{s}"'],
            capture_output=True,
            text=True,
            timeout=5,
        )
        return proc.returncode == 0
    except (OSError, subprocess.SubprocessError):
        return False


def run_micro_probe(
    config: EngineConfig,
    ledger: SQLiteLedger,
    *,
    notify: bool = False,
) -> dict[str, Any]:
    """Fast (~1s) awake-time probe checking Bilibili CLI + ledger backlog + Notion cache freshness."""
    bili = probe_bilibili_cli(
        config.bilibili_folder_ids,
        expected_account=config.accounts.get("bilibili", ""),
        tz=ZoneInfo(config.timezone),
    )
    brief = ledger.compile_agent_brief(
        accounts=config.accounts,
        tiktok_account=config.tiktok_account,
        tiktok_starts_on=config.tiktok_starts_on,
        bilibili_folder_ids=config.bilibili_folder_ids,
    )
    idle_s = get_macos_idle_seconds()
    result = {
        "checked_at": datetime.now(ZoneInfo(config.timezone)).isoformat(),
        "macos_idle_seconds": idle_s,
        "already_finished_today": brief["already_finished_today"],
        "pending_ledger_items": brief["pending_items_count"],
        "bilibili_live": {
            "account_verified": bili["account_verified"],
            "accessible_count": bili["accessible_count"],
            "positive_empty": bili["positive_empty"],
            "items": bili.get("items", []),
        },
        "notion_cache": brief["notion_dedup_cache"],
        "next_action": (
            "Process Bilibili items or run full BrowserOS neo 4-platform sweep"
            if bili["accessible_count"] > 0 or brief["pending_items_count"] > 0
            else "Bilibili verified empty; run Neo Saved Helpers to check XHS/Douyin/TikTok"
        ),
    }
    if notify:
        send_macos_notification(
            "Favorites Engine",
            f"Bilibili: {bili['accessible_count']} · Pending: {brief['pending_items_count']}",
            result["next_action"],
        )
    return result
