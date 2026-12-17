#!/usr/bin/env python3
"""Deterministic preflight validator for social-publish campaigns (LINUX DO + RedNote delegation)."""
from __future__ import annotations

import argparse
import importlib.util
import json
from pathlib import Path
import re
import sys
from typing import Any

SCRIPTS_DIR = Path(__file__).resolve().parent
XHS_SCRIPT = SCRIPTS_DIR / "check_xiaohongshu.py"
IMAGE_EXTS = {".png", ".jpg", ".jpeg", ".webp", ".heic"}

HARDCODED_USER_RE = re.compile(r"/Users/[A-Za-z0-9_.-]+/")
PLACEHOLDER_RE = re.compile(r"\b(?:TBD|TODO|FIXME)\b")
META_LINE_RE = re.compile(r"^\s*(?:[-*]\s+)?(?:\*\*)?([^:*：\n]+?)(?:\*\*)?\s*[:：]\s*(.+?)\s*$")
CHECKBOX_LINE_RE = re.compile(r"^\s*[-*]\s+\[[ xX]\]")

# Exact 5 required items from social-publish/references/linux-do.md (#开源推广)
OPEN_SOURCE_DECLARATION_HEADER = "本帖使用社区开源推广"
OPEN_SOURCE_DECLARATION_ITEMS: tuple[str, ...] = (
    "我的帖子已经打上 #开源推广 标签",
    "我的开源项目完整开源，无未开源部分",
    "我的开源项目已链接认可 LINUX DO 社区",
    "我帖子内的项目介绍，AI生成、润色内容部分已截图发出",
    "以上选择我承诺是永久有效的，接受社区和佬友监督",
)
AFFIRMATIVE_RE = re.compile(r"[:：]\s*(?:\*\*)?\s*([^\s*]+)")


def _load_xhs_module():
    spec = importlib.util.spec_from_file_location("check_xiaohongshu", XHS_SCRIPT)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"Unable to load {XHS_SCRIPT}")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _parse_metadata(text: str) -> dict[str, str]:
    """Parse top-level key: value metadata lines before the body separator."""
    meta: dict[str, str] = {}
    for line in text.splitlines():
        stripped = line.strip()
        if stripped == "---" and meta:
            break
        if stripped.startswith("#### "):
            break
        m = META_LINE_RE.match(line)
        if not m:
            continue
        key = m.group(1).strip().lower()
        val = m.group(2).strip()
        if key not in meta:
            meta[key] = val
    return meta


def _parse_tags(raw: str) -> list[str]:
    """Extract ordered tag tokens from a Tags metadata value."""
    cleaned = re.sub(r"[`\[\]()]", " ", raw)
    parts = [p.strip().lstrip("#").strip() for p in re.split(r"[,，、+/|>]+", cleaned)]
    tags = [p for p in parts if p]
    if len(tags) == 1 and " " in tags[0]:
        space_parts = [p.strip().lstrip("#").strip() for p in tags[0].split() if p.strip()]
        if len(space_parts) > 1:
            tags = space_parts
    return tags


def _check_declaration_item(lines: list[str], item_text: str) -> tuple[bool, str | None]:
    """Verify one declaration line exists, uses '是' format (not checkboxes), and is answered '是'."""
    for line in lines:
        if item_text not in line:
            continue
        if CHECKBOX_LINE_RE.match(line):
            return False, f"Declaration item '{item_text}' uses markdown checkbox instead of '是' format"
        after = line.split(item_text, 1)[1]
        m = AFFIRMATIVE_RE.search(after)
        answer = m.group(1).strip() if m else ""
        if answer != "是":
            return False, f"Declaration item '{item_text}' must be answered '是' (got {answer!r})"
        return True, None
    return False, f"Missing required 开源推广 declaration item: '{item_text}'"


def check_linux_do(package_dir: Path) -> dict[str, Any]:
    """Validate a LINUX DO package directory against references/linux-do.md."""
    package_dir = Path(package_dir)
    errors: list[str] = []
    warnings: list[str] = []
    metrics: dict[str, Any] = {}

    post_path = package_dir / "POST.md"
    checklist_path = package_dir / "CHECKLIST.md"
    if not post_path.is_file():
        return {
            "ok": False,
            "channel": "linux-do",
            "path": str(package_dir),
            "errors": [f"Missing required POST.md in {package_dir}"],
            "warnings": [],
            "metrics": {},
        }

    if not checklist_path.is_file():
        warnings.append("Missing CHECKLIST.md (recommended for backlink, tag-group, and AI-text audit)")

    text = post_path.read_text(encoding="utf-8")
    lines = text.splitlines()

    if HARDCODED_USER_RE.search(text):
        errors.append("POST.md contains hardcoded machine home path")
    if PLACEHOLDER_RE.search(text):
        errors.append("POST.md contains unresolved placeholder (TBD/TODO/FIXME)")

    meta = _parse_metadata(text)
    route_raw = meta.get("route") or meta.get("路线") or ""
    category = meta.get("category") or meta.get("分类") or meta.get("版块") or ""
    tags_raw = meta.get("tags") or meta.get("标签") or ""
    backlink_raw = (
        meta.get("repo backlink verified")
        or meta.get("backlink verified")
        or meta.get("backlink")
        or meta.get("仓库回链")
        or ""
    )

    tags = _parse_tags(tags_raw)
    metrics["tags"] = tags
    metrics["category"] = category

    if "公益推广" in route_raw or ("公益推广" in tags and "开源推广" not in route_raw and "开源推广" not in tags):
        route = "公益推广"
    elif "普通推广" in route_raw:
        route = "普通推广"
    else:
        route = "开源推广"
    metrics["route"] = route

    if not category:
        errors.append("POST.md is missing required Category metadata")

    if route == "开源推广":
        if "开源推广" not in tags:
            errors.append("Missing required '开源推广' tag in Tags metadata")
        else:
            promo_idx = tags.index("开源推广")
            if promo_idx == 0:
                errors.append(
                    "A primary category tag (类版块组, e.g. '软件开发') must precede '开源推广' in Tags"
                )

        if OPEN_SOURCE_DECLARATION_HEADER not in text:
            errors.append(
                f"Missing required 开源推广 declaration header ('{OPEN_SOURCE_DECLARATION_HEADER}')"
            )

        passed_items = 0
        for item in OPEN_SOURCE_DECLARATION_ITEMS:
            ok, err = _check_declaration_item(lines, item)
            if ok:
                passed_items += 1
            elif err:
                errors.append(err)
        metrics["declaration_items_valid"] = passed_items

        backlink_lower = backlink_raw.strip().lower()
        if not backlink_raw or backlink_lower in {"no", "false", "否", "unverified", "pending", "none"}:
            errors.append(
                "Missing or unverified 'Repo backlink verified' metadata (LINUX DO repo backlink is required for #开源推广)"
            )
    elif route == "公益推广":
        if "公益推广" not in tags:
            errors.append("Missing required '公益推广' tag in Tags metadata")
        elif tags.index("公益推广") == 0:
            errors.append("A primary category tag (类版块组) must precede '公益推广' in Tags")

    assets_dir = package_dir / "assets"
    image_files = (
        sorted(p for p in assets_dir.iterdir() if p.is_file() and p.suffix.lower() in IMAGE_EXTS)
        if assets_dir.is_dir()
        else []
    )
    metrics["asset_images"] = len(image_files)

    return {
        "ok": not errors,
        "channel": "linux-do",
        "path": str(package_dir),
        "errors": errors,
        "warnings": warnings,
        "metrics": metrics,
    }


def discover_xhs_packages(xhs_root: Path) -> list[Path]:
    """Find xiaohongshu/ directly (if POST.md present) or xiaohongshu/<note-slug>/ sub-packages."""
    xhs_root = Path(xhs_root)
    if (xhs_root / "POST.md").is_file():
        return [xhs_root]
    pkgs = sorted(
        p for p in xhs_root.iterdir() if p.is_dir() and (p / "POST.md").is_file()
    )
    return pkgs


def check_campaign(
    target_dir: Path,
    *,
    channel: str = "auto",
    copy_only: bool = False,
    ocr: bool = False,
) -> dict[str, Any]:
    """Validate a campaign root or single-channel package directory."""
    target_dir = Path(target_dir).resolve()
    if not target_dir.is_dir():
        raise ValueError(f"Directory not found: {target_dir}")

    results: list[dict[str, Any]] = []

    if channel == "linux-do" or (channel == "auto" and target_dir.name == "linux-do"):
        results.append(check_linux_do(target_dir))
    elif channel == "xiaohongshu" or (
        channel == "auto"
        and (target_dir.name == "xiaohongshu" or target_dir.parent.name == "xiaohongshu")
    ):
        xhs_mod = _load_xhs_module()
        pkgs = discover_xhs_packages(target_dir)
        if not pkgs:
            raise ValueError(f"No RedNote POST.md packages found under {target_dir}")
        for pkg in pkgs:
            res = xhs_mod.check_package(pkg, copy_only=copy_only, ocr=ocr)
            results.append({"channel": "xiaohongshu", "path": str(pkg), **res})
    else:
        linux_do_dir = target_dir / "linux-do"
        if linux_do_dir.is_dir():
            results.append(check_linux_do(linux_do_dir))

        xhs_dir = target_dir / "xiaohongshu"
        if xhs_dir.is_dir():
            xhs_mod = _load_xhs_module()
            pkgs = discover_xhs_packages(xhs_dir)
            if not pkgs:
                results.append(
                    {
                        "ok": False,
                        "channel": "xiaohongshu",
                        "path": str(xhs_dir),
                        "errors": [f"No RedNote POST.md packages found under {xhs_dir}"],
                        "warnings": [],
                        "metrics": {},
                    }
                )
            else:
                for pkg in pkgs:
                    res = xhs_mod.check_package(pkg, copy_only=copy_only, ocr=ocr)
                    results.append({"channel": "xiaohongshu", "path": str(pkg), **res})

    if not results:
        raise ValueError(
            f"No supported channel directories (linux-do/, xiaohongshu/) found under {target_dir}"
        )

    all_errors = [
        f"[{r['channel']}:{Path(r['path']).name}] {e}" for r in results for e in r["errors"]
    ]
    all_warnings = [
        f"[{r['channel']}:{Path(r['path']).name}] {w}" for r in results for w in r["warnings"]
    ]

    return {
        "ok": all(r["ok"] for r in results),
        "target": str(target_dir),
        "checked_count": len(results),
        "results": results,
        "errors": all_errors,
        "warnings": all_warnings,
    }


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Preflight validator for social-publish campaigns (LINUX DO + RedNote delegation)."
    )
    parser.add_argument(
        "target_dir",
        type=Path,
        help="Campaign root directory or single channel package directory (linux-do/ or xiaohongshu/)",
    )
    parser.add_argument(
        "--channel",
        choices=("auto", "linux-do", "xiaohongshu"),
        default="auto",
        help="Force channel mode instead of directory auto-detection (default: auto).",
    )
    parser.add_argument(
        "--copy-only",
        action="store_true",
        help="Forwarded to check_xiaohongshu.py for RedNote copy-only validation.",
    )
    parser.add_argument(
        "--ocr",
        action="store_true",
        help="Forwarded to check_xiaohongshu.py for macOS Vision OCR/QR slide scan.",
    )
    parser.add_argument("--json", action="store_true", help="Print structured JSON output.")
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    try:
        report = check_campaign(
            args.target_dir,
            channel=args.channel,
            copy_only=args.copy_only,
            ocr=args.ocr,
        )
    except (ValueError, RuntimeError) as exc:
        if args.json:
            print(json.dumps({"ok": False, "errors": [str(exc)], "warnings": []}, ensure_ascii=False))
        else:
            print(f"ERROR: {exc}", file=sys.stderr)
        return 2

    if args.json:
        print(json.dumps(report, ensure_ascii=False, indent=2))
    else:
        status = "PASS" if report["ok"] else "FAIL"
        print(f"{status}: {report['target']} ({report['checked_count']} package(s))")
        for r in report["results"]:
            sub = "PASS" if r["ok"] else "FAIL"
            print(f"  [{sub}] {r['channel']} ({r['path']}) {r.get('metrics', {})}")
            for err in r["errors"]:
                print(f"    ERROR: {err}")
            for warn in r["warnings"]:
                print(f"    WARN: {warn}")

    return 0 if report["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
