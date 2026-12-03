#!/usr/bin/env python3
"""Read-only macOS .app bundle verification helper (metadata, codesign, process path, explicit scan dirs)."""
from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import plistlib
import shutil
import subprocess
import sys
from typing import Any

ALLOWLISTED_PLIST_KEYS = (
    "CFBundleIdentifier",
    "CFBundleName",
    "CFBundleDisplayName",
    "CFBundleShortVersionString",
    "CFBundleVersion",
    "CFBundleExecutable",
    "LSMinimumSystemVersion",
)
ALLOWLISTED_CODESIGN_FIELDS = {
    "Identifier",
    "TeamIdentifier",
    "Flags",
    "Signature",
}


def read_bundle_metadata(app_path: Path) -> dict[str, Any]:
    resolved = app_path.resolve()
    if not resolved.exists():
        return {"status": "failed", "error": f"App bundle does not exist: {resolved}"}
    if not resolved.is_dir() or resolved.suffix != ".app":
        return {"status": "failed", "error": f"Target is not a .app directory: {resolved}"}
    plist_path = resolved / "Contents" / "Info.plist"
    if not plist_path.is_file():
        return {"status": "failed", "error": f"Missing Info.plist: {plist_path}"}
    try:
        with plist_path.open("rb") as handle:
            raw = plistlib.load(handle)
    except Exception as exc:
        return {"status": "failed", "error": f"Malformed Info.plist: {exc}"}
    if not isinstance(raw, dict):
        return {"status": "failed", "error": "Info.plist root must be a dictionary."}

    metadata = {
        key: raw[key]
        for key in ALLOWLISTED_PLIST_KEYS
        if key in raw and isinstance(raw[key], (str, int, float, bool))
    }
    bundle_id = metadata.get("CFBundleIdentifier")
    executable_name = metadata.get("CFBundleExecutable")
    if not isinstance(bundle_id, str) or not bundle_id.strip():
        return {"status": "failed", "error": "Info.plist is missing a valid CFBundleIdentifier."}
    executable_path = (resolved / "Contents" / "MacOS" / executable_name) if isinstance(executable_name, str) and executable_name else None
    executable_exists = bool(executable_path and executable_path.is_file())
    return {
        "status": "passed" if executable_exists else "failed",
        "bundle_path": str(resolved),
        "plist_path": str(plist_path),
        "metadata": metadata,
        "executable_path": str(executable_path) if executable_path else None,
        "executable_exists": executable_exists,
        **({} if executable_exists else {"error": f"Executable not found at {executable_path}"}),
    }


def check_codesign(app_path: Path) -> dict[str, Any]:
    codesign_bin = shutil.which("codesign")
    if not codesign_bin:
        return {"status": "unavailable", "reason": "codesign binary not found"}
    try:
        verify = subprocess.run(
            [codesign_bin, "--verify", "--deep", "--strict", str(app_path)],
            capture_output=True,
            text=True,
            check=False,
        )
        details = subprocess.run(
            [codesign_bin, "-dv", "--verbose=2", str(app_path)],
            capture_output=True,
            text=True,
            check=False,
        )
    except OSError as exc:
        return {"status": "unavailable", "reason": f"Could not execute codesign: {exc}"}

    parsed: dict[str, Any] = {}
    authorities: list[str] = []
    for line in (details.stderr + "\n" + details.stdout).splitlines():
        if "=" not in line:
            continue
        key, val = line.split("=", 1)
        key, val = key.strip(), val.strip()
        if key == "Authority":
            authorities.append(val)
        elif key in ALLOWLISTED_CODESIGN_FIELDS:
            parsed[key] = val
    if authorities:
        parsed["Authority"] = authorities

    return {
        "status": "passed" if verify.returncode == 0 else "failed",
        "verify_returncode": verify.returncode,
        "verify_stderr": verify.stderr.strip(),
        "details": parsed,
    }


def check_running_processes(executable_path: str | None) -> dict[str, Any]:
    if not executable_path:
        return {"status": "unavailable", "reason": "No executable path resolved from Info.plist"}
    ps_bin = shutil.which("ps")
    if not ps_bin:
        return {"status": "unavailable", "reason": "ps binary not found"}
    try:
        proc = subprocess.run([ps_bin, "-axo", "pid=,comm="], capture_output=True, text=True, check=False)
    except OSError as exc:
        return {"status": "unavailable", "reason": f"Could not execute ps: {exc}"}
    if proc.returncode != 0:
        return {"status": "unavailable", "reason": f"ps exited with code {proc.returncode}"}

    target_resolved = str(Path(executable_path).resolve())
    target_name = Path(executable_path).name
    matching_installed: list[dict[str, Any]] = []
    other_same_name: list[dict[str, Any]] = []

    for line in proc.stdout.splitlines():
        stripped = line.strip()
        if not stripped:
            continue
        parts = stripped.split(None, 1)
        if len(parts) != 2:
            continue
        pid_str, comm = parts[0], parts[1].strip()
        try:
            pid = int(pid_str)
        except ValueError:
            continue
        comm_path = Path(comm)
        try:
            comm_resolved = str(comm_path.resolve()) if comm_path.is_absolute() and comm_path.exists() else comm
        except OSError:
            comm_resolved = comm
        if comm_resolved == target_resolved or comm == executable_path:
            matching_installed.append({"pid": pid, "executable": comm})
        elif comm_path.name == target_name:
            other_same_name.append({"pid": pid, "executable": comm})

    return {
        "status": "passed",
        "target_executable": target_resolved,
        "matching_installed": matching_installed,
        "other_same_executable_name": other_same_name,
    }


def scan_explicit_dirs(target_app: Path, bundle_id: str | None, scan_dirs: list[Path]) -> dict[str, Any]:
    if not scan_dirs:
        return {"status": "not_requested", "scanned_dirs": [], "duplicates": [], "skipped_paths": []}
    if not bundle_id:
        return {"status": "unavailable", "reason": "No CFBundleIdentifier available to match duplicates"}

    target_resolved = target_app.resolve()
    duplicates: list[dict[str, Any]] = []
    skipped_paths: list[dict[str, str]] = []
    scanned_dirs: list[str] = []

    for raw_dir in scan_dirs:
        root = raw_dir.expanduser()
        if not root.exists():
            skipped_paths.append({"path": str(root), "reason": "does not exist"})
            continue
        if not root.is_dir():
            skipped_paths.append({"path": str(root), "reason": "not a directory"})
            continue
        if not os.access(root, os.R_OK | os.X_OK):
            skipped_paths.append({"path": str(root), "reason": "unreadable directory"})
            continue
        scanned_dirs.append(str(root.resolve()))

        def on_error(err: OSError):
            skipped_paths.append({"path": str(err.filename or root), "reason": err.strerror or str(err)})

        for current_root, dirnames, _ in os.walk(root, onerror=on_error, followlinks=False):
            kept_dirs = []
            for dname in list(dirnames):
                candidate = Path(current_root) / dname
                if dname.endswith(".app"):
                    # Do not descend inside .app bundles
                    try:
                        cand_resolved = candidate.resolve()
                    except OSError as exc:
                        skipped_paths.append({"path": str(candidate), "reason": str(exc)})
                        continue
                    if cand_resolved == target_resolved:
                        continue
                    plist_path = candidate / "Contents" / "Info.plist"
                    if not plist_path.is_file():
                        continue
                    try:
                        with plist_path.open("rb") as handle:
                            raw = plistlib.load(handle)
                    except Exception as exc:
                        skipped_paths.append({"path": str(plist_path), "reason": f"unreadable plist: {exc}"})
                        continue
                    if isinstance(raw, dict) and raw.get("CFBundleIdentifier") == bundle_id:
                        duplicates.append({
                            "path": str(cand_resolved),
                            "bundle_id": bundle_id,
                            "short_version": raw.get("CFBundleShortVersionString"),
                            "build_version": raw.get("CFBundleVersion"),
                        })
                else:
                    kept_dirs.append(dname)
            dirnames[:] = kept_dirs

    status = "incomplete" if skipped_paths else "passed"
    return {
        "status": status,
        "scanned_dirs": scanned_dirs,
        "duplicates": sorted(duplicates, key=lambda item: item["path"]),
        "skipped_paths": skipped_paths,
    }


def verify_app(app_path: Path, scan_dirs: list[Path] | None = None) -> dict[str, Any]:
    bundle = read_bundle_metadata(app_path)
    if bundle["status"] != "passed":
        return {
            "ok": False,
            "bundle": bundle,
            "codesign": {"status": "skipped", "reason": "Bundle metadata check failed"},
            "processes": {"status": "skipped", "reason": "Bundle metadata check failed"},
            "duplicate_scan": {"status": "skipped", "reason": "Bundle metadata check failed"},
        }

    resolved_app = Path(bundle["bundle_path"])
    codesign = check_codesign(resolved_app)
    processes = check_running_processes(bundle.get("executable_path"))
    duplicate_scan = scan_explicit_dirs(resolved_app, bundle["metadata"].get("CFBundleIdentifier"), scan_dirs or [])

    failed = codesign["status"] == "failed" or bool(duplicate_scan.get("duplicates"))
    return {
        "ok": not failed,
        "bundle": bundle,
        "codesign": codesign,
        "processes": processes,
        "duplicate_scan": duplicate_scan,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Read-only macOS .app verification: Info.plist metadata, codesign, running executable path, and optional explicit-directory duplicate scan."
    )
    parser.add_argument("app", type=Path, help="Explicit path to the installed .app bundle.")
    parser.add_argument(
        "--scan-dir",
        action="append",
        type=Path,
        default=[],
        help="Explicit directory to scan for other .app copies with the same CFBundleIdentifier (repeatable).",
    )
    parser.add_argument("--json", action="store_true", help="Emit JSON output (default format; flag kept for CLI clarity).")
    args = parser.parse_args(argv)
    result = verify_app(args.app, scan_dirs=args.scan_dir)
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
