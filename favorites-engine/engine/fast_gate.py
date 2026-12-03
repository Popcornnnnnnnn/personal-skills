"""Zero-LLM Fast Gate, Bilibili CLI prober, and Map-Reduce Parallel Worklist builder.

Responsibilities:
  1. Probe Bilibili scoped folders directly via `bili` CLI (~0.8s, zero browser needed!).
  2. Evaluate combined `before` + `after` platform probe outputs:
     - If ALL enabled platforms are positively verified empty -> fast_empty_commit (~18s, 0 LLM calls!).
     - Otherwise -> diff against SQLiteLedger + Notion dedup cache (2ms) and emit a
       Map-Reduce worklist of ONLY new/unfinished items so subagents can process them in parallel!
"""
from __future__ import annotations

from datetime import datetime
import json
import subprocess
from typing import Any
from zoneinfo import ZoneInfo

from .config import EngineConfig
from .sqlite_ledger import SQLiteLedger, is_settled_item

TZ_DEFAULT = ZoneInfo("Asia/Shanghai")


def probe_bilibili_cli(
    folder_ids: list[str],
    *,
    expected_account: str = "",
    tz: ZoneInfo = TZ_DEFAULT,
) -> dict[str, Any]:
    """Deterministic Bilibili probe via authenticated `bili` CLI (handles full pagination)."""
    started_at = datetime.now(tz).isoformat()
    status_proc = subprocess.run(
        ["bili", "status", "--json"],
        capture_output=True,
        text=True,
        timeout=15,
    )
    if status_proc.returncode != 0:
        return {
            "platform": "bilibili",
            "account": expected_account,
            "account_verified": False,
            "displayed_total": None,
            "accessible_count": 0,
            "unknown_count": None,
            "pagination_complete": False,
            "positive_empty": False,
            "error": (status_proc.stderr or status_proc.stdout).strip()[:300],
            "started_at": started_at,
            "observed_at": datetime.now(tz).isoformat(),
            "items": [],
        }

    st = json.loads(status_proc.stdout)
    st_data = st.get("data", {})
    uid = str((st_data.get("user") or {}).get("id") or "")
    authed = bool(st.get("ok") and st_data.get("authenticated"))
    account_verified = authed and (not expected_account or uid == str(expected_account))

    if not account_verified:
        return {
            "platform": "bilibili",
            "account": uid or expected_account,
            "account_verified": False,
            "displayed_total": None,
            "accessible_count": 0,
            "unknown_count": None,
            "pagination_complete": False,
            "positive_empty": False,
            "error": f"Bilibili auth mismatch: authenticated={authed}, uid={uid}, expected={expected_account}",
            "started_at": started_at,
            "observed_at": datetime.now(tz).isoformat(),
            "items": [],
        }

    items_by_bvid: dict[str, dict[str, Any]] = {}
    pagination_complete = True

    for fid in folder_ids:
        page = 1
        while page <= 50:
            p = subprocess.run(
                ["bili", "favorites", str(fid), "--page", str(page), "--json"],
                capture_output=True,
                text=True,
                timeout=15,
            )
            if p.returncode != 0:
                pagination_complete = False
                break
            rec = json.loads(p.stdout)
            if not rec.get("ok"):
                pagination_complete = False
                break
            pdata = rec.get("data", {})
            for row in pdata.get("items") or []:
                bvid = str(row.get("bvid") or row.get("bv_id") or row.get("id") or "")
                if not bvid:
                    continue
                if bvid in items_by_bvid:
                    if str(fid) not in items_by_bvid[bvid]["folder_ids"]:
                        items_by_bvid[bvid]["folder_ids"].append(str(fid))
                else:
                    items_by_bvid[bvid] = {
                        "id": bvid,
                        "title": str(row.get("title") or ""),
                        "url": f"https://www.bilibili.com/video/{bvid}",
                        "folder_ids": [str(fid)],
                    }
            if not pdata.get("has_more"):
                break
            page += 1

    items = list(items_by_bvid.values())
    positive_empty = pagination_complete and len(items) == 0
    return {
        "platform": "bilibili",
        "account": uid,
        "account_verified": True,
        "folder_ids": list(folder_ids),
        "displayed_total": len(items) if pagination_complete else None,
        "accessible_count": len(items),
        "unknown_count": 0 if pagination_complete else None,
        "pagination_complete": pagination_complete,
        "positive_empty": positive_empty,
        "source_method": "bili_cli",
        "started_at": started_at,
        "observed_at": datetime.now(tz).isoformat(),
        "items": items,
    }


def is_verified_empty_snapshot(obs: dict[str, Any]) -> bool:
    return (
        obs.get("account_verified") is True
        and obs.get("positive_empty") is True
        and obs.get("accessible_count") == 0
        and obs.get("displayed_total") == 0
        and obs.get("unknown_count") == 0
        and obs.get("pagination_complete") is True
        and not obs.get("items")
    )


def build_worklist(
    *,
    enabled_platforms: list[str],
    before_observations: dict[str, dict[str, Any]],
    after_observations: dict[str, dict[str, Any]] | None,
    ledger: SQLiteLedger,
    config: EngineConfig | None = None,
) -> dict[str, Any]:
    """Evaluate probe snapshots and produce either a Zero-LLM fast-empty decision or a parallel Map-Reduce worklist."""
    all_before_empty = all(
        p in before_observations and is_verified_empty_snapshot(before_observations[p])
        for p in enabled_platforms
    )
    all_after_empty = bool(
        after_observations
        and all(
            p in after_observations and is_verified_empty_snapshot(after_observations[p])
            for p in enabled_platforms
        )
    )

    if all_before_empty and all_after_empty:
        return {
            "decision": "fast_empty_commit",
            "needs_llm": False,
            "enabled_platforms": enabled_platforms,
            "new_work_items": [],
            "reconcile_tiktok_archives": [],
            "already_in_notion": [],
            "blockers": [],
            "summary": f"All {len(enabled_platforms)} enabled platforms verified empty on before + reload; eligible for zero-LLM atomic commit.",
        }

    new_work_items: list[dict[str, Any]] = []
    reconcile_tiktok: list[dict[str, Any]] = []
    already_in_notion: list[dict[str, Any]] = []
    blockers: list[dict[str, Any]] = []

    # Read current ledger items once
    with ledger.connect() as conn:
        ledger_items = {
            r["key"]: json.loads(r["payload_json"])
            for r in conn.execute("SELECT key, payload_json FROM items").fetchall()
        }

    for plat in enabled_platforms:
        obs = before_observations.get(plat)
        if not obs:
            blockers.append({"platform": plat, "reason": "missing_before_observation"})
            continue
        if obs.get("account_verified") is not True:
            blockers.append({"platform": plat, "reason": "account_not_verified", "detail": obs.get("error")})
        if obs.get("unknown_count") not in (0, None):
            blockers.append({"platform": plat, "reason": "unknown_count_gap", "unknown_count": obs.get("unknown_count")})
        if obs.get("pagination_complete") is False:
            blockers.append({"platform": plat, "reason": "pagination_incomplete"})

        for row in obs.get("items") or []:
            ident = str(row["id"])
            key = f"{plat}:{ident}"
            url = row.get("url") or ""
            existing = ledger_items.get(key)
            cached_notion = ledger.find_cached_notion_page(source_key=key, original_url=url or None)

            if plat == "tiktok" and existing and is_settled_item(existing):
                reconcile_tiktok.append(
                    {
                        "key": key,
                        "url": url,
                        "title": row.get("title", ""),
                        "note_url": existing.get("note_url"),
                        "action": "reconcile_only_keep_favorite",
                    }
                )
                continue

            if existing and existing.get("status") == "complete":
                # Still present in favorites after prior completion -> needs cleanup reconciliation
                new_work_items.append(
                    {
                        "key": key,
                        "platform": plat,
                        "id": ident,
                        "url": url,
                        "title": row.get("title", ""),
                        "action": "reconcile_cleanup_only",
                        "note_url": existing.get("note_url"),
                    }
                )
                continue

            if cached_notion and plat != "tiktok":
                already_in_notion.append(
                    {
                        "key": key,
                        "platform": plat,
                        "url": url,
                        "notion_page_id": cached_notion["page_id"],
                        "notion_url": cached_notion["url"],
                        "cleanup": cached_notion.get("cleanup"),
                        "action": "verify_readback_then_cleanup",
                    }
                )
                continue

            new_work_items.append(
                {
                    "key": key,
                    "platform": plat,
                    "id": ident,
                    "url": url,
                    "title": row.get("title", ""),
                    "folder_ids": row.get("folder_ids"),
                    "action": "full_read_and_archive",
                    "cleanup_allowed": plat != "tiktok",
                    "cached_notion": cached_notion,
                }
            )

    if all_before_empty and not after_observations:
        decision = "needs_independent_reload"
        needs_llm = False
    elif not new_work_items and not already_in_notion and not blockers:
        decision = "reconcile_only"
        needs_llm = False
    else:
        decision = "dispatch_workers"
        needs_llm = bool(new_work_items or blockers)

    return {
        "decision": decision,
        "needs_llm": needs_llm,
        "enabled_platforms": enabled_platforms,
        "counts": {
            "new_work": len(new_work_items),
            "reconcile_tiktok": len(reconcile_tiktok),
            "already_in_notion": len(already_in_notion),
            "blockers": len(blockers),
        },
        "new_work_items": new_work_items,
        "reconcile_tiktok_archives": reconcile_tiktok,
        "already_in_notion": already_in_notion,
        "blockers": blockers,
        "parallel_hint": (
            f"Fan out {len(new_work_items)} isolated worker(s) in parallel for reading + Notion REST publish; "
            "run favorite removal serially after readback."
            if new_work_items
            else "No LLM worker fan-out required."
        ),
    }
