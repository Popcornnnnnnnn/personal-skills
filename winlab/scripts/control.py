"""Read from SSH stdin with isolated Python. Never import modules from the job."""
import hashlib
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys

op, job, expected = sys.argv[1:]
root = Path.home() / "WinLab"
active = root / "work" / "winlab-active"
jobdir = active / job
verified = active / (job + ".verified")


def check(condition, message):
    if not condition:
        sys.exit(message)


def settle():
    # A disconnected SSH client may have missed the scheduler's finally block.
    script = r"""
    $ErrorActionPreference = 'Stop'
    $name = 'WinLab-JOB_ID'
    $task = Get-ScheduledTask -TaskPath '\' | Where-Object TaskName -eq $name
    if ($task) {
        if ($task.State -ne 'Ready' -or $task.Actions.WorkingDirectory -ne
            "$env:USERPROFILE\WinLab\work\winlab-active\JOB_ID") { exit 1 }
        Unregister-ScheduledTask -InputObject $task -Confirm:$false
    }
    """
    subprocess.run(["powershell.exe", "-NoProfile", "-NonInteractive", "-Command",
                    script.replace("JOB_ID", job)], check=True)


def cleanup():
    shutil.rmtree(verified)
    active.rmdir()


check(re.fullmatch("[0-9a-f]{24}", job), "Invalid job ID")
for path in (root, active.parent, active, jobdir, verified):
    check(not path.is_symlink() and not path.is_junction(), "Unexpected redirect")
if op == "status":
    info = {"state": "idle", "free_GB": shutil.disk_usage(root).free // 10**9}
    if active.exists() and any(active.iterdir()):
        info["state"] = "busy or interrupted"
        for entry in active.iterdir():
            if re.fullmatch("[0-9a-f]{24}", entry.stem):
                info["job"] = entry.stem
                if entry.suffix == ".verified":
                    info["state"] = "cleanup pending"
                elif (entry / "exit").is_file():
                    info["state"] = "ready to collect"
                elif not (entry / "work").exists():
                    info["state"] = "uploading or starting"
    print(json.dumps(info))
elif op == "reserve":
    # Only the job directory owns a reservation. An empty parent after a
    # disconnected mkdir/rmdir is reusable under the controller lock.
    active.mkdir(exist_ok=True)
    check(not any(active.iterdir()), "Device busy. Check winlab status.")
    jobdir.mkdir()
    if any(entry != jobdir for entry in active.iterdir()):
        jobdir.rmdir()
        sys.exit("Concurrent reservation")
elif op == "clean":
    if verified.exists():
        cleanup()
    else:
        check(all(f.name == "test.pyz" for f in jobdir.iterdir()), "Not an unstarted upload")
        settle()
        (jobdir / "test.pyz").unlink(missing_ok=True)
        jobdir.rmdir()
        active.rmdir()
elif op in ("collect", "release"):
    check((jobdir / "exit").is_file(), "No completion record. Keep job for inspection.")
    archive = jobdir / "results.zip"
    check(not archive.is_symlink() and archive.is_file(), "Invalid results")
    with archive.open("rb") as f:
        digest = hashlib.file_digest(f, "sha256").hexdigest()
    rejected = jobdir / "rejected"
    if op == "collect":
        print(json.dumps({"sha256": digest, "exit": int((jobdir / "exit").read_text()),
                          "rejected": json.loads(rejected.read_text()) if rejected.exists() else []}))
    else:
        check(digest == expected, "Results changed, keeping job")
        settle()
        jobdir.rename(verified)
        if not (verified / "rejected").exists():
            cleanup()
