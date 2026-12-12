#!/usr/bin/env python3
"""Unified domestic shopping CLI wrapper delegating to the configured shop-research-mcp backend."""

from __future__ import annotations

import json
import os
from pathlib import Path
import shutil
import subprocess
import sys

SINGLE_PLATFORMS = {"jd", "taobao", "tmall", "xianyu", "goofish", "smzdm", "all"}
SUBCOMMANDS = {"search", "detail", "reviews", "status", "resume", "keepalive"}


def _load_settings() -> dict:
    settings_path = Path.home() / ".config/personal-skills/settings.json"
    if not settings_path.is_file():
        return {}
    try:
        data = json.loads(settings_path.read_text(encoding="utf-8"))
    except Exception:
        return {}
    shop_cfg = data.get("shop_search")
    return shop_cfg if isinstance(shop_cfg, dict) else {}


def resolve_shop_research_bin() -> str | None:
    """Resolve an explicitly configured or PATH-installed shop-research executable."""
    candidates: list[str] = []
    env_bin = os.environ.get("SHOP_RESEARCH_BIN", "").strip()
    if env_bin:
        candidates.append(env_bin)

    cfg = _load_settings()
    cfg_bin = str(cfg.get("shop_research_bin") or "").strip()
    if cfg_bin:
        candidates.append(cfg_bin)

    which_bin = shutil.which("shop-research")
    if which_bin:
        candidates.append(which_bin)

    for raw in candidates:
        p = Path(raw).expanduser()
        if p.is_file() and os.access(p, os.X_OK):
            return str(p)
    return None


def translate_argv(argv: list[str]) -> list[str]:
    """Translate shorthand `<platform> <keyword> [flags]` into `shop-research` CLI args."""
    if not argv or argv[0] in ("-h", "--help"):
        return ["--help"]
    first = argv[0].lower()
    if first in SUBCOMMANDS:
        return [first, *argv[1:]]
    if first in SINGLE_PLATFORMS:
        if len(argv) < 2:
            return ["search", "--help"]
        keyword = argv[1]
        rest = argv[2:]
        return ["search", keyword, "--platforms", first, *rest]
    return argv


def main(argv: list[str] | None = None) -> int:
    raw_args = list(sys.argv[1:] if argv is None else argv)
    bin_path = resolve_shop_research_bin()
    if not bin_path:
        print(
            json.dumps(
                {
                    "status": "error",
                    "error": (
                        "shop-research CLI is not configured. Install shop-research-mcp and set "
                        "shop_search.shop_research_bin in ~/.config/personal-skills/settings.json "
                        "or SHOP_RESEARCH_BIN."
                    ),
                },
                ensure_ascii=False,
            )
        )
        return 1

    cmd = [bin_path, *translate_argv(raw_args)]
    proc = subprocess.run(cmd)
    return proc.returncode


if __name__ == "__main__":
    raise SystemExit(main())
