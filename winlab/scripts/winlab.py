#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.11"
# dependencies = ["rich>=13,<15"]
# ///
"""Run one trusted test on the shared Windows desktop."""

import argparse
import base64
import fcntl
import hashlib
import json
import os
from pathlib import Path
import re
import secrets
import shutil
import subprocess
import sys
import tempfile
import zipfile

HERE = Path(__file__).resolve().parent
PROFILE = Path.home() / ".config/personal-skills/profiles/winlab"
OPTIONS = ["-oBatchMode=yes", "-oStrictHostKeyChecking=yes", "-oConnectTimeout=12",
           "-oForwardAgent=no", "-oClearAllForwardings=yes"]


def filename(name):
    if (not name or name in (".", "..") or name.endswith((".", " "))
            or re.search(r'[<>:"/\\|?*\x00-\x1f]', name)
            or re.fullmatch(r"CON|PRN|AUX|NUL|CONIN\$|CONOUT\$|(?:COM|LPT)[1-9¹²³]",
                         name.split(".")[0].rstrip(), re.I)):
        raise ValueError(f"Expected a single Windows filename, got {name!r}")
    return name


def package(target, command, files):
    names = {"out"}
    with zipfile.ZipFile(target, "x") as z:
        z.write(HERE / "worker.py", "__main__.py")
        z.writestr("argv.json", json.dumps(command))
        for path in files:
            name = filename(path.name)
            if name.casefold() in names or path.is_symlink() or not path.is_file():
                raise ValueError(f"Invalid or duplicate input: {path}")
            z.write(path, "input/" + name)
            names.add(name.casefold())


def unpack(archive, dest, expected):
    with archive.open("rb") as f:
        if hashlib.file_digest(f, "sha256").hexdigest() != expected:
            raise ValueError("Transfer failed verification")
    with zipfile.ZipFile(archive) as z:
        for info in z.infolist():
            with z.open(info) as src, (dest / filename(info.filename)).open("xb") as out:
                shutil.copyfileobj(src, out)


def ssh(host, command, data=None):
    return subprocess.run(["ssh", "-T", *OPTIONS, host, command], input=data,
                          stdout=subprocess.PIPE, check=True).stdout


def control(host, action, job, digest="-"):
    if not re.fullmatch("[0-9a-f]{24}", job):
        raise ValueError("Invalid job ID")
    result = ssh(host, f'source ~/WinLab/env.sh && python -I - {action} {job} {digest}',
                 (HERE / "control.py").read_bytes())
    return json.loads(result) if result.strip() else None


def transfer(src, dst):
    subprocess.run(["scp", "-q", *OPTIONS, str(src), str(dst)], check=True)


def run(host, job, args, temp):
    command = args.command
    if command[:1] == ["--"]:
        command = command[1:]
    if not command:
        raise ValueError("Expected a command after --")
    bundle = temp / "test.pyz"
    package(bundle, command, args.input)
    script = f"$id='{job}'\n" + (HERE / "desktop.ps1").read_text()
    encoded = base64.b64encode(script.encode("utf-16le")).decode()
    control(host, "reserve", job)
    try:
        transfer(bundle, f"{host}:WinLab/work/winlab-active/{job}/test.pyz")
    except (subprocess.CalledProcessError, OSError, KeyboardInterrupt):
        control(host, "clean", job)
        raise
    ssh(host, f"powershell.exe -NoProfile -NonInteractive -EncodedCommand {encoded}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="action", required=True)
    sub.add_parser("status", help="Check connectivity, disk space and occupancy")
    test = sub.add_parser("run", help="Run one command, return its output and clean up")
    test.add_argument("-i", "--input", type=Path, action="append", default=[],
                      help="Copy one file into the workspace (repeatable)")
    test.add_argument("command", nargs=argparse.REMAINDER, help="-- PROGRAM [ARG ...]")
    collect = sub.add_parser("collect", help="Recover a completed job after interruption")
    collect.add_argument("job")
    clean = sub.add_parser("clean", help="Remove your unstarted upload or finish verified cleanup")
    clean.add_argument("job")
    for p in (test, collect):
        p.add_argument("-o", "--output", type=Path, help="New local results directory")
    args = parser.parse_args()
    os.umask(0o077)
    host = (PROFILE / "host").read_text().strip()
    if not re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9_-]*", host):
        raise ValueError("Configure one SSH alias in the local profile")
    job = getattr(args, "job", None) or secrets.token_hex(12)
    if args.action == "status":
        state = control(host, "status", job)
        if sys.stdout.isatty():
            from rich.console import Console
            from rich.panel import Panel
            Console().print(Panel("   ".join(f"{k}: {v}" for k, v in state.items()),
                                  title="WinLab", style="bright_cyan on grey7", expand=False))
        else:
            print(json.dumps(state))
        return 0
    with (PROFILE / "lock").open("a") as lock, tempfile.TemporaryDirectory() as tmp:
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            sys.exit("WinLab is busy. Retry later.")
        if args.action == "clean":
            control(host, "clean", job)
            return 0
        if args.output and args.output.exists():
            raise ValueError("Choose a new results directory")
        temp = Path(tmp)
        print(f"WinLab job {job}", file=sys.stderr)
        if args.action == "run":
            run(host, job, args, temp)
        result = control(host, "collect", job)
        archive = temp / "results.zip"
        transfer(f"{host}:WinLab/work/winlab-active/{job}/results.zip", archive)
        dest = args.output or Path(tempfile.mkdtemp(prefix="winlab-"))
        if args.output:
            dest.mkdir(parents=True)
        unpack(archive, dest, result["sha256"])
        print(f"Results: {dest.resolve()}", file=sys.stderr)
        control(host, "release", job, result["sha256"])
        if result.get("rejected"):
            print(f"Unsupported output retained on Windows: {result['rejected']!r}. "
                  f"Check {job}.verified/work/out before cleanup.", file=sys.stderr)
        with (dest / "console.log").open("rb") as log:
            shutil.copyfileobj(log, sys.stdout.buffer)
        return result["exit"] if 0 <= result["exit"] < 256 else 1


if __name__ == "__main__":
    try:
        sys.exit(main())
    except subprocess.CalledProcessError:
        sys.exit("Transport or desktop failed. Check winlab status before retrying.")
    except (OSError, ValueError, zipfile.BadZipFile) as exc:
        sys.exit(f"WinLab: {exc}")
