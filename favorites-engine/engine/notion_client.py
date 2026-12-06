"""Direct Notion REST API client for Reading Inbox: incremental dedup sync + verified publishing.

Eliminates MCP nested-argument serialization failures (Nov 26 64-minute outage) and
cloud-skill 404 write-blocks (Dec 3) by talking directly to api.notion.com/v1
with automatic GET readback verification and a local SQLite dedup cache.
"""
from __future__ import annotations

from datetime import datetime
import hashlib
import json
from pathlib import Path
import re
import time
from typing import Any
import urllib.error
import urllib.request
from zoneinfo import ZoneInfo

from .config import DEFAULT_NOTION_PROFILE_SKILL, DEFAULT_NOTION_WRITING_SKILL
from .sqlite_ledger import SQLiteLedger

NOTION_API_BASE = "https://api.notion.com/v1"
NOTION_VERSION = "2022-06-28"
USER_AGENT = "FavoritesEngine/0.1"
TZ_DEFAULT = ZoneInfo("Asia/Shanghai")

# Human-owned Reading Inbox fields that automation MUST leave untouched.
HUMAN_OWNED_FIELDS = frozenset({"Tags", "My Notes", "Next", "Reading Status", "Topic", "Read On", "Last read", "Times read", "Mark as read"})


def _rich_text_segments(text: str, max_chunk: int = 1900) -> list[dict[str, Any]]:
    """Convert inline Markdown (**bold**, *italic*, `code`, [label](url)) into Notion rich_text."""
    if not text:
        return []
    pattern = re.compile(
        r"(\[([^\]]+)\]\((https?://[^\s)]+)\)|\*\*([^*]+)\*\*|`([^`]+)`|\*([^*]+)\*)"
    )
    out: list[dict[str, Any]] = []
    pos = 0
    for m in pattern.finditer(text):
        if m.start() > pos:
            plain = text[pos : m.start()]
            for i in range(0, len(plain), max_chunk):
                out.append({"type": "text", "text": {"content": plain[i : i + max_chunk]}})
        if m.group(2) is not None and m.group(3) is not None:
            out.append(
                {
                    "type": "text",
                    "text": {"content": m.group(2)[:max_chunk], "link": {"url": m.group(3)}},
                }
            )
        elif m.group(4) is not None:
            out.append(
                {
                    "type": "text",
                    "text": {"content": m.group(4)[:max_chunk]},
                    "annotations": {"bold": True},
                }
            )
        elif m.group(5) is not None:
            out.append(
                {
                    "type": "text",
                    "text": {"content": m.group(5)[:max_chunk]},
                    "annotations": {"code": True},
                }
            )
        elif m.group(6) is not None:
            out.append(
                {
                    "type": "text",
                    "text": {"content": m.group(6)[:max_chunk]},
                    "annotations": {"italic": True},
                }
            )
        pos = m.end()
    if pos < len(text):
        tail = text[pos:]
        for i in range(0, len(tail), max_chunk):
            out.append({"type": "text", "text": {"content": tail[i : i + max_chunk]}})
    return out


def markdown_to_notion_blocks(markdown_text: str) -> list[dict[str, Any]]:
    """Deterministic Markdown -> Notion API blocks converter (pure stdlib)."""
    blocks: list[dict[str, Any]] = []
    lines = markdown_text.splitlines()
    i = 0
    while i < len(lines):
        line = lines[i]
        stripped = line.strip()
        if not stripped:
            i += 1
            continue

        # Fenced code block
        if stripped.startswith("```"):
            lang = stripped[3:].strip().lower() or "plain text"
            code_lines: list[str] = []
            i += 1
            while i < len(lines) and not lines[i].strip().startswith("```"):
                code_lines.append(lines[i])
                i += 1
            if i < len(lines):
                i += 1
            code_text = "\n".join(code_lines)
            notion_lang = lang if lang in {
                "python", "javascript", "typescript", "bash", "shell", "json", "yaml",
                "markdown", "sql", "swift", "go", "rust", "html", "css", "plain text",
            } else "plain text"
            blocks.append(
                {
                    "object": "block",
                    "type": "code",
                    "code": {
                        "language": notion_lang,
                        "rich_text": [
                            {"type": "text", "text": {"content": code_text[j : j + 1900]}}
                            for j in range(0, max(1, len(code_text)), 1900)
                        ],
                    },
                }
            )
            continue

        # Divider
        if stripped in {"---", "***", "___"}:
            blocks.append({"object": "block", "type": "divider", "divider": {}})
            i += 1
            continue

        # Headings
        if stripped.startswith("### "):
            blocks.append(
                {
                    "object": "block",
                    "type": "heading_3",
                    "heading_3": {"rich_text": _rich_text_segments(stripped[4:].strip())},
                }
            )
            i += 1
            continue
        if stripped.startswith("## "):
            blocks.append(
                {
                    "object": "block",
                    "type": "heading_2",
                    "heading_2": {"rich_text": _rich_text_segments(stripped[3:].strip())},
                }
            )
            i += 1
            continue
        if stripped.startswith("# "):
            blocks.append(
                {
                    "object": "block",
                    "type": "heading_1",
                    "heading_1": {"rich_text": _rich_text_segments(stripped[2:].strip())},
                }
            )
            i += 1
            continue

        # Blockquote / Callout
        if stripped.startswith("> "):
            quote_lines = [stripped[2:].strip()]
            i += 1
            while i < len(lines) and lines[i].strip().startswith("> "):
                quote_lines.append(lines[i].strip()[2:].strip())
                i += 1
            blocks.append(
                {
                    "object": "block",
                    "type": "quote",
                    "quote": {"rich_text": _rich_text_segments(" ".join(quote_lines))},
                }
            )
            continue

        # Bulleted list
        if re.match(r"^[-*+]\s+", stripped):
            item_text = re.sub(r"^[-*+]\s+", "", stripped)
            blocks.append(
                {
                    "object": "block",
                    "type": "bulleted_list_item",
                    "bulleted_list_item": {"rich_text": _rich_text_segments(item_text)},
                }
            )
            i += 1
            continue

        # Numbered list
        if re.match(r"^\d+\.\s+", stripped):
            item_text = re.sub(r"^\d+\.\s+", "", stripped)
            blocks.append(
                {
                    "object": "block",
                    "type": "numbered_list_item",
                    "numbered_list_item": {"rich_text": _rich_text_segments(item_text)},
                }
            )
            i += 1
            continue

        # Regular paragraph (merge consecutive plain lines)
        para_lines = [stripped]
        i += 1
        while (
            i < len(lines)
            and lines[i].strip()
            and not lines[i].strip().startswith(("#", "```", "> ", "-", "*", "+"))
            and not re.match(r"^\d+\.\s+", lines[i].strip())
            and lines[i].strip() not in {"---", "***", "___"}
        ):
            para_lines.append(lines[i].strip())
            i += 1
        blocks.append(
            {
                "object": "block",
                "type": "paragraph",
                "paragraph": {"rich_text": _rich_text_segments(" ".join(para_lines))},
            }
        )

    return blocks


def _extract_plain_text(prop: dict[str, Any] | None) -> str:
    if not prop:
        return ""
    ptype = prop.get("type")
    if ptype == "title":
        return "".join(t.get("plain_text", "") for t in prop.get("title", []))
    if ptype == "rich_text":
        return "".join(t.get("plain_text", "") for t in prop.get("rich_text", []))
    if ptype == "select":
        sel = prop.get("select")
        return sel.get("name", "") if isinstance(sel, dict) else ""
    if ptype == "url":
        return prop.get("url") or ""
    return ""


def _summarize_notion_page(page: dict[str, Any]) -> dict[str, Any]:
    props = page.get("properties", {})
    return {
        "page_id": page["id"],
        "url": page.get("url", ""),
        "title": _extract_plain_text(props.get("Title")),
        "source": _extract_plain_text(props.get("Source")),
        "source_key": _extract_plain_text(props.get("Source Key")),
        "original_url": _extract_plain_text(props.get("Original")),
        "cleanup": _extract_plain_text(props.get("Cleanup")),
        "route": _extract_plain_text(props.get("Route")),
        "progress": _extract_plain_text(props.get("Progress")),
        "last_edited_time": page.get("last_edited_time", ""),
    }


def verify_local_writing_skill() -> dict[str, Any]:
    """Verify local canonical notion-writing skill + profile (avoids cloud connector 404 deadlocks)."""
    paths = [DEFAULT_NOTION_WRITING_SKILL, DEFAULT_NOTION_PROFILE_SKILL]
    verified: list[dict[str, Any]] = []
    for p in paths:
        if p.is_file():
            raw = p.read_bytes()
            verified.append(
                {
                    "path": str(p),
                    "bytes": len(raw),
                    "sha256": hashlib.sha256(raw).hexdigest(),
                }
            )
    return {
        "ok": len(verified) > 0,
        "local_skills": verified,
    }


class NotionRestClient:
    """Pure-stdlib Notion REST client with automatic retry and readback verification."""

    def __init__(self, token: str, database_id: str, tz: ZoneInfo = TZ_DEFAULT) -> None:
        self.token = token.strip()
        self.database_id = database_id.strip()
        self.tz = tz
        self._schema_cache: dict[str, Any] | None = None

    def request_json(self, method: str, path: str, body: dict[str, Any] | None = None) -> dict[str, Any]:
        url = f"{NOTION_API_BASE}{path}"
        data = json.dumps(body, ensure_ascii=False).encode("utf-8") if body is not None else None
        headers = {
            "Authorization": f"Bearer {self.token}",
            "Notion-Version": NOTION_VERSION,
            "User-Agent": USER_AGENT,
        }
        if data is not None:
            headers["Content-Type"] = "application/json"

        last_err: Exception | None = None
        for attempt in range(5):
            req = urllib.request.Request(url, data=data, headers=headers, method=method)
            try:
                with urllib.request.urlopen(req, timeout=30) as resp:
                    return json.loads(resp.read().decode("utf-8"))
            except urllib.error.HTTPError as exc:
                last_err = exc
                err_body = exc.read().decode("utf-8", errors="replace")
                if exc.code == 429:
                    retry_after = float(exc.headers.get("Retry-After") or (1.5 * (attempt + 1)))
                    time.sleep(min(retry_after, 15.0))
                    continue
                if exc.code in {500, 502, 503, 504} and attempt < 4:
                    time.sleep(1.2 * (attempt + 1))
                    continue
                raise RuntimeError(f"Notion API {method} {path} failed HTTP {exc.code}: {err_body[:400]}") from exc
            except urllib.error.URLError as exc:
                last_err = exc
                if attempt < 4:
                    time.sleep(1.0 * (attempt + 1))
                    continue
                raise RuntimeError(f"Notion API {method} {path} network error: {exc}") from exc
        raise RuntimeError(f"Notion API {method} {path} exhausted retries: {last_err}")

    def get_database_schema(self, *, refresh: bool = False) -> dict[str, Any]:
        if self._schema_cache is None or refresh:
            self._schema_cache = self.request_json("GET", f"/databases/{self.database_id}")
        return self._schema_cache

    def sync_dedup_cache(self, ledger: SQLiteLedger, *, full: bool = False) -> dict[str, Any]:
        """Incrementally sync Reading Inbox metadata into SQLite for ~2ms local dedup lookups."""
        t0 = time.monotonic()
        watermark = None if full else ledger.get_notion_cache_watermark()
        body: dict[str, Any] = {
            "page_size": 100,
            "sorts": [{"timestamp": "last_edited_time", "direction": "descending"}],
        }
        if watermark:
            body["filter"] = {
                "timestamp": "last_edited_time",
                "last_edited_time": {"on_or_after": watermark},
            }

        fetched: list[dict[str, Any]] = []
        cursor: str | None = None
        pages_scanned = 0
        while True:
            req_body = dict(body)
            if cursor:
                req_body["start_cursor"] = cursor
            resp = self.request_json("POST", f"/databases/{self.database_id}/query", req_body)
            pages_scanned += 1
            for row in resp.get("results", []):
                fetched.append(_summarize_notion_page(row))
            if not resp.get("has_more"):
                break
            cursor = resp.get("next_cursor")
            if not cursor:
                break

        upserted = ledger.upsert_notion_cache(fetched)
        elapsed_ms = round((time.monotonic() - t0) * 1000, 1)
        return {
            "mode": "full" if full or not watermark else "incremental",
            "previous_watermark": watermark,
            "new_watermark": ledger.get_notion_cache_watermark(),
            "api_pages_queried": pages_scanned,
            "rows_synced": upserted,
            "total_cached": ledger.stats()["notion_cache"],
            "elapsed_ms": elapsed_ms,
        }

    def resolve_source_option(self, source_name: str) -> str:
        schema = self.get_database_schema()
        opts = [
            o["name"]
            for o in schema.get("properties", {}).get("Source", {}).get("select", {}).get("options", [])
        ]
        if source_name in opts:
            return source_name
        lower_map = {o.lower(): o for o in opts}
        if source_name.lower() in lower_map:
            return lower_map[source_name.lower()]
        return "Other" if "Other" in opts else (opts[0] if opts else source_name)

    def build_page_properties(
        self,
        *,
        title: str,
        source: str,
        source_key: str,
        original_url: str,
        agent: str,
        route: str = "Note",
        cleanup: str = "Pending",
        ai_read: str = "Complete",
        archive: str = "Verified",
        progress: str = "Done",
        summary: str = "",
        why: str = "",
        batch_day: str | None = None,
        added_day: str | None = None,
    ) -> dict[str, Any]:
        today = datetime.now(self.tz).date().isoformat()
        resolved_source = self.resolve_source_option(source)
        props: dict[str, Any] = {
            "Title": {"title": [{"type": "text", "text": {"content": title[:200]}}]},
            "Source": {"select": {"name": resolved_source}},
            "Source Key": {"rich_text": [{"type": "text", "text": {"content": source_key}}]},
            "Original": {"url": original_url},
            "Route": {"select": {"name": route}},
            "Cleanup": {"select": {"name": cleanup}},
            "AI Read": {"select": {"name": ai_read}},
            "Archive": {"select": {"name": archive}},
            "Progress": {"select": {"name": progress}},
            "Added": {"date": {"start": added_day or today}},
            "Batch Day": {"date": {"start": batch_day or today}},
            "Agent": {"rich_text": [{"type": "text", "text": {"content": agent}}]},
        }
        if summary:
            props["Summary"] = {"rich_text": [{"type": "text", "text": {"content": summary[:1900]}}]}
        if why:
            props["Why"] = {"rich_text": [{"type": "text", "text": {"content": why[:1900]}}]}

        # Safety invariant: never set human-owned fields
        assert not (set(props.keys()) & HUMAN_OWNED_FIELDS), "Attempted to write human-owned Notion fields!"
        return props

    def readback_page(self, page_id: str) -> dict[str, Any]:
        """Independently read back a Notion page's properties + full block text + SHA-256."""
        page = self.request_json("GET", f"/pages/{page_id}")
        blocks: list[dict[str, Any]] = []
        cursor: str | None = None
        while True:
            q = f"?page_size=100{f'&start_cursor={cursor}' if cursor else ''}"
            resp = self.request_json("GET", f"/blocks/{page_id}/children{q}")
            blocks.extend(resp.get("results", []))
            if not resp.get("has_more"):
                break
            cursor = resp.get("next_cursor")
            if not cursor:
                break

        plain_lines: list[str] = []
        for blk in blocks:
            btype = blk.get("type", "")
            inner = blk.get(btype, {})
            if isinstance(inner, dict) and "rich_text" in inner:
                plain_lines.append("".join(t.get("plain_text", "") for t in inner["rich_text"]))

        body_text = "\n".join(plain_lines)
        summary = _summarize_notion_page(page)
        return {
            **summary,
            "block_count": len(blocks),
            "body_chars": len(body_text),
            "body_sha256": hashlib.sha256(body_text.encode("utf-8")).hexdigest(),
            "observed_at": datetime.now(self.tz).isoformat(),
            "body_preview": body_text[:400],
        }

    def publish_article(
        self,
        *,
        title: str,
        markdown_body: str,
        source: str,
        source_key: str,
        original_url: str,
        agent: str,
        route: str = "Note",
        cleanup: str = "Pending",
        ai_read: str = "Complete",
        summary: str = "",
        why: str = "",
        batch_day: str | None = None,
        ledger: SQLiteLedger | None = None,
        dry_run: bool = False,
    ) -> dict[str, Any]:
        """Create a Reading Inbox page + append all blocks + perform independent GET readback."""
        skill_check = verify_local_writing_skill()
        if not skill_check["ok"]:
            raise RuntimeError("Local notion-writing skill could not be verified; aborting write.")

        props = self.build_page_properties(
            title=title,
            source=source,
            source_key=source_key,
            original_url=original_url,
            agent=agent,
            route=route,
            cleanup=cleanup,
            ai_read=ai_read,
            summary=summary,
            why=why,
            batch_day=batch_day,
        )
        blocks = markdown_to_notion_blocks(markdown_body)
        if dry_run:
            return {
                "dry_run": True,
                "database_id": self.database_id,
                "properties": props,
                "block_count": len(blocks),
                "local_skill_verified": True,
            }

        # Notion create-page accepts up to 100 children initially; append remaining chunks of 100.
        created = self.request_json(
            "POST",
            "/pages",
            {
                "parent": {"database_id": self.database_id},
                "properties": props,
                "children": blocks[:100],
            },
        )
        page_id = created["id"]
        for offset in range(100, len(blocks), 100):
            self.request_json(
                "PATCH",
                f"/blocks/{page_id}/children",
                {"children": blocks[offset : offset + 100]},
            )

        # Set Note URL property to canonical page URL if property exists
        page_url = created.get("url", "")
        if page_url:
            try:
                self.request_json("PATCH", f"/pages/{page_id}", {"properties": {"Note": {"url": page_url}}})
            except RuntimeError:
                pass

        # Independent readback verification
        readback = self.readback_page(page_id)
        if readback["source_key"] != source_key or readback["block_count"] < len(blocks):
            raise RuntimeError(
                f"Independent readback mismatch for {page_id}: expected source_key={source_key} "
                f"and >={len(blocks)} blocks, got {readback}"
            )

        if ledger is not None:
            ledger.upsert_notion_cache([readback])

        return {
            "verified": True,
            "page_id": page_id,
            "url": readback["url"],
            "source_key": source_key,
            "readback": readback,
        }

    def update_cleanup_status(self, page_id: str, cleanup: str = "Removed") -> dict[str, Any]:
        """Update Cleanup select property on an existing page and independently read it back."""
        self.request_json(
            "PATCH",
            f"/pages/{page_id}",
            {"properties": {"Cleanup": {"select": {"name": cleanup}}}},
        )
        rb = self.readback_page(page_id)
        if rb["cleanup"] != cleanup:
            raise RuntimeError(f"Cleanup readback mismatch: expected {cleanup!r}, got {rb['cleanup']!r}")
        return {"verified": True, "page_id": page_id, "cleanup": rb["cleanup"], "observed_at": rb["observed_at"]}
