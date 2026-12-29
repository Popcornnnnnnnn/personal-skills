#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.10"
# dependencies = ["rich==15.0.0"]
# ///
"""Read-only source diagnostics. Never print tool payloads or collect browser sessions."""
import argparse
import json
import re
import shutil
import subprocess

from route import ROUTES, UNSAFE_BILI_VERSIONS

TOOLS = ("agent-reach", "opencli", "gh", "bili", "yt-dlp", "linkget", "ffmpeg", "whisper-cli")
HOST = {"web": "native search", "x": "SocialData", "wechat": "ChatVault",
        "reddit": "browser post + replies", "xiaohongshu": "browser note + replies",
        "boss": "jobs + description", "facebook": "profile + search",
        "notion": "Notion", "youtube": "browser transcript",
        "bilibili": "caption text", "xiaoyuzhou": "local ASR"}
PROBES = {
    "github": ("gh", "api", "repos/python/cpython", "--jq", "{full_name}"),
    "bilibili": ("bili", "hot", "-n", "1", "--json"),
    "v2ex": ("agent-reach", "v2ex", "hot", "--limit", "1"),
    "youtube": ("agent-reach", "youtube", "search", "python tutorial", "--limit", "1"),
    "web": ("curl", "-q", "-fsS", "--max-time", "12", "https://docs.python.org/3/library/pathlib.html"),
}
READY = {"ready", "unverified", "search_ready"}
STATUSES = READY | {"not_added", "needs_setup", "needs_login", "needs_user_action", "cooldown", "broken"}


def run(*args):
    try:
        proc = subprocess.run(args, stdin=subprocess.DEVNULL, capture_output=True, timeout=25)
        if args[0] == "curl":
            return {"ok": proc.returncode == 0 and b"PurePath" in proc.stdout}
        data = json.loads(proc.stdout)
        if isinstance(data, dict) and (proc.returncode == 0 or data.get("ok") is False):
            return data
    except (OSError, subprocess.SubprocessError, ValueError):
        pass
    return {}


def probe(site, status):
    args = PROBES[site]
    if args[0] == "agent-reach" and status not in READY:
        return "skipped"
    if status in {"needs_user_action", "needs_login", "broken"} or (site != "web" and status == "cooldown"):
        return "skipped"
    data = run(*args)
    if site == "github":
        return "gh repo OK" if data.get("full_name") == "python/cpython" and data.get("ok", True) is True else "gh failed"
    if site == "web":
        return "HTTP text OK" if data.get("ok") else "HTTP failed"
    if data.get("ok") is not True:
        error = data.get("error")
        code = error.get("code") if isinstance(error, dict) else None
        return code if code in ("NEED_LOGIN", "RATE_LIMITED", "PLATFORM_BLOCKED", "TIMEOUT") else "failed"
    payload = data.get("data", data)
    rows = payload.get("items") if isinstance(payload, dict) else None
    if not isinstance(rows, list) or not any(
        isinstance(r, dict) and isinstance(r.get("title"), str) and r["title"].strip() for r in rows
    ):
        return "empty"
    return {"bilibili": "bili hot OK", "v2ex": "hot OK", "youtube": "search OK"}[site]


def result(*args):
    value = run(*args).get("result")
    return value if isinstance(value, dict) else {}


def report(live=False):
    installed = {name: bool(shutil.which(name)) for name in TOOLS}
    info = result("agent-reach", "doctor")
    version = info.get("version")
    if not isinstance(version, str) or not re.fullmatch(r"\d+\.\d+\.\d+", version):
        version = None
    channels = {}
    if isinstance(info.get("channels"), list):
        for row in info["channels"]:
            if (isinstance(row, dict) and isinstance(row.get("channel"), str)
                    and isinstance(row.get("status"), str) and row["status"] in STATUSES):
                channels[row["channel"]] = row["status"]
    browser = result("agent-reach", "browser", "status")
    bridge = ("connected" if browser.get("opencli_connected") is True else
              "disconnected" if browser.get("running") is True else
              "idle" if browser.get("extension_version") else "unverified")
    link = run("linkget", "doctor", "--json", "--non-interactive") if installed["linkget"] else {}
    rows = []
    for site in sorted({key.split(".")[0] for key in ROUTES}):
        name = "twitter" if site == "x" else site
        status = channels.get(name, "unavailable")
        if site in ("notion", "wechat"):
            status = "n/a"
        check = probe(site, status) if live and site in PROBES else None
        if site == "bilibili" and version in UNSAFE_BILI_VERSIONS and status in READY:
            status = "upgrade_required"
        rows.append(dict(site=site, reach=status, probe=check,
                         host_check=HOST.get(site, "site content")))
    return dict(reach_version=version, tools=installed, bridge=bridge,
                linkget_ok=link["ok"] if isinstance(link.get("ok"), bool) else None,
                live=live, channels=rows)


def render(data):
    from rich.console import Console
    from rich.table import Table

    console = Console(highlight=False, markup=False)
    table = Table(title="Read Sources  /  " + ("Public probes" if data["live"] else "Local checks"),
                  border_style="bright_black", header_style="bold cyan")
    for title in ("Source", "Reach (local)", "Live probe", "Check in host"):
        table.add_column(title)
    for row in data["channels"]:
        status, actual = row["reach"], row["probe"]
        style = "green" if actual and actual.endswith(" OK") else (
            "yellow" if actual or status in ("broken", "cooldown", "needs_user_action", "needs_login") else "")
        table.add_row(row["site"], status, actual or "—", row["host_check"], style=style)
    console.print(table)
    console.print("Reach", data["reach_version"] or "unavailable", "· OpenCLI bridge", data["bridge"],
                  "· LinkGet", {True: "OK", False: "failed"}.get(data["linkget_ok"], "unknown"))
    missing = [name for name, found in data["tools"].items() if not found]
    if missing:
        console.print("Missing commands:", ", ".join(missing), style="yellow")
    console.print("Host checks are pending. Search and HTTP probes do not verify full content.", style="dim")


def main():
    parser = argparse.ArgumentParser(prog="read-sources", description=__doc__)
    doctor = parser.add_subparsers(required=True).add_parser("doctor", help="Inspect tools and source readiness")
    doctor.add_argument("--json", action="store_true", help="Print a machine-readable report")
    doctor.add_argument("--live", action="store_true",
                        help="Probe public GitHub, Bilibili, V2EX, YouTube search and HTTP content")
    args = parser.parse_args()
    data = report(args.live)
    if args.json:
        print(json.dumps(data))
    else:
        render(data)


if __name__ == "__main__":
    main()
