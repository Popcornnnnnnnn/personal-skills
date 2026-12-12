"""Runtime configuration loader for favorites-engine.

Strictly reads private account IDs, Notion database IDs, and token paths from
local owner configuration files under ~/.config/ — never hardcodes private
identifiers or credentials inside the plugin package.
"""
from __future__ import annotations

from dataclasses import dataclass, field
import json
import os
from pathlib import Path
from typing import Any

DEFAULT_STATE_ROOT = Path.home() / "Library/Application Support/saved-content-review"
DEFAULT_ENGINE_CONFIG = Path.home() / ".config/favorites-engine/config.json"
DEFAULT_PERSONAL_SKILLS_SETTINGS = Path.home() / ".config/personal-skills/settings.json"
DEFAULT_TIKTOK_PROFILE = Path.home() / ".config/personal-skills/profiles/saved-content-review/tiktok.json"
DEFAULT_DAILY_BRIEF_CONFIG = Path.home() / ".config/daily-brief-publisher/config.json"
DEFAULT_NOTION_WRITING_SKILL = Path(__file__).resolve().parents[2] / "notion-writing/SKILL.md"
DEFAULT_NOTION_PROFILE_SKILL = Path.home() / ".config/personal-skills/profiles/notion-writing/SKILL.md"
DEFAULT_NOTION_READING_INBOX_REF = Path.home() / ".config/personal-skills/profiles/notion-writing/references/reading-inbox.md"


@dataclass
class EngineConfig:
    state_root: Path = DEFAULT_STATE_ROOT
    db_path: Path = field(default_factory=lambda: DEFAULT_STATE_ROOT / "ledger.sqlite")
    accounts: dict[str, str] = field(default_factory=dict)
    tiktok_account: str | None = None
    tiktok_starts_on: str | None = None
    bilibili_folder_ids: list[str] = field(default_factory=list)
    notion_token_file: Path | None = None
    reading_inbox_db_id: str | None = None
    reading_inbox_data_source_id: str | None = None
    timezone: str = "Asia/Shanghai"
    extra: dict[str, Any] = field(default_factory=dict)

    def load_notion_token(self) -> str:
        env_tok = os.environ.get("FAVORITES_ENGINE_NOTION_TOKEN") or os.environ.get("NOTION_TOKEN")
        if env_tok and env_tok.strip():
            return env_tok.strip()
        if self.notion_token_file and self.notion_token_file.is_file():
            return self.notion_token_file.read_text(encoding="utf-8").strip()
        raise FileNotFoundError(
            "No Notion API token found. Set FAVORITES_ENGINE_NOTION_TOKEN or configure notion_token_file."
        )


def _read_json(path: Path) -> dict[str, Any]:
    if not path.is_file():
        return {}
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        return data if isinstance(data, dict) else {}
    except (OSError, json.JSONDecodeError):
        return {}


def _extract_reading_inbox_id_from_profile() -> tuple[str | None, str | None]:
    """Read local private reading-inbox reference if present (never hardcoded)."""
    import re

    db_id = None
    ds_id = None
    for candidate in (DEFAULT_NOTION_READING_INBOX_REF, DEFAULT_NOTION_PROFILE_SKILL):
        if not candidate.is_file():
            continue
        text = candidate.read_text(encoding="utf-8", errors="replace")
        if not db_id:
            m = re.search(
                r"(?:Reading\s+Inbox|database)[^\n]{0,80}?([0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12})",
                text,
                re.I,
            )
            if m:
                db_id = m.group(1)
        if not ds_id:
            m2 = re.search(
                r"data[_\s-]*source[^\n]{0,60}?([0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12})",
                text,
                re.I,
            )
            if m2:
                ds_id = m2.group(1)
    return db_id, ds_id


def load_config(
    *,
    state_root: str | Path | None = None,
    config_path: str | Path | None = None,
) -> EngineConfig:
    cfg_file = Path(config_path).expanduser() if config_path else DEFAULT_ENGINE_CONFIG
    custom = _read_json(cfg_file)

    root = Path(state_root or custom.get("state_root") or DEFAULT_STATE_ROOT).expanduser()
    db_path = Path(custom.get("db_path") or (root / "ledger.sqlite")).expanduser()

    # Load accounts from ~/.config/personal-skills/settings.json unless overridden
    settings = _read_json(DEFAULT_PERSONAL_SKILLS_SETTINGS)
    scr = settings.get("saved_content_review", {})
    accounts = dict(scr.get("accounts", {}))
    if isinstance(custom.get("accounts"), dict):
        accounts.update({k: str(v) for k, v in custom["accounts"].items()})

    # Load TikTok scope from local profile if present
    tiktok_cfg = _read_json(DEFAULT_TIKTOK_PROFILE)
    tiktok_account = custom.get("tiktok_account") or tiktok_cfg.get("account")
    tiktok_starts_on = custom.get("tiktok_starts_on") or tiktok_cfg.get("starts_on")

    # Load Bilibili folder scope from trial.json if present
    trial = _read_json(root / "trial.json")
    bili_folders = list(
        custom.get("bilibili_folder_ids")
        or trial.get("bilibili_scope", {}).get("folder_ids")
        or []
    )

    # Load Notion token path (reuses daily-brief-publisher config if present)
    db_pub = _read_json(DEFAULT_DAILY_BRIEF_CONFIG)
    tok_raw = custom.get("notion_token_file") or db_pub.get("notion_token_file")
    notion_token_file = Path(tok_raw).expanduser() if tok_raw else None

    # Resolve Reading Inbox DB ID from config or local private profile
    prof_db_id, prof_ds_id = _extract_reading_inbox_id_from_profile()
    reading_inbox_db_id = (
        custom.get("reading_inbox_db_id")
        or os.environ.get("FAVORITES_ENGINE_NOTION_DB_ID")
        or prof_db_id
    )
    reading_inbox_ds_id = custom.get("reading_inbox_data_source_id") or prof_ds_id

    return EngineConfig(
        state_root=root,
        db_path=db_path,
        accounts=accounts,
        tiktok_account=tiktok_account,
        tiktok_starts_on=tiktok_starts_on,
        bilibili_folder_ids=[str(f) for f in bili_folders],
        notion_token_file=notion_token_file,
        reading_inbox_db_id=reading_inbox_db_id,
        reading_inbox_data_source_id=reading_inbox_ds_id,
        timezone=str(custom.get("timezone") or trial.get("timezone") or "Asia/Shanghai"),
        extra=custom,
    )
