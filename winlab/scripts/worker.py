"""Entry point of the disposable test zipapp. Runs in the interactive user session."""

import ctypes
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import traceback
import zipfile


def contain_processes():
    # The worker keeps the only job handle until it exits. Normal descendants
    # inherit membership, so leftovers cannot overlap the next desktop test.
    kernel = ctypes.WinDLL("kernel32", use_last_error=True)
    handle = ctypes.c_void_p
    kernel.CreateJobObjectW.restype = handle
    kernel.SetInformationJobObject.argtypes = [handle, ctypes.c_int, handle, ctypes.c_uint]
    kernel.AssignProcessToJobObject.argtypes = [handle, handle]
    job = kernel.CreateJobObjectW(None, None)
    # JOBOBJECT_EXTENDED_LIMIT_INFORMATION on 64-bit Windows.
    limits = ctypes.create_string_buffer(144)
    ctypes.c_uint32.from_buffer(limits, 16).value = 0x2000  # KILL_ON_JOB_CLOSE
    if (not job or not kernel.SetInformationJobObject(job, 9, limits, len(limits))
            or not kernel.AssignProcessToJobObject(job, -1)):
        raise ctypes.WinError(ctypes.get_last_error())


folder = Path(sys.argv[0]).resolve().parent
work = folder / "work"
out = work / "out"
work.mkdir()
out.mkdir()
os.chdir(work)
tools = folder.parents[2] / "tools"
python = tools / "python"
os.environ["PATH"] = os.pathsep.join(map(str, (
    python, python / "Scripts", tools / "node", os.environ["PATH"]
)))
os.environ.update(TMP=str(work), TEMP=str(work), WINLAB_OUT=str(out),
                  PYTHONUTF8="1", WINAPP_CLI_TELEMETRY_OPTOUT="1")
with (out / "console.log").open("xb") as log:
    try:
        if ctypes.windll.shell32.IsUserAnAdmin():
            raise RuntimeError("Refusing elevated test session")
        contain_processes()
        with zipfile.ZipFile(folder / "test.pyz") as bundle:
            command = json.loads(bundle.read("argv.json"))
            for name in bundle.namelist():
                if name.startswith("input/"):
                    with bundle.open(name) as src, Path(name[6:]).open("xb") as dest:
                        shutil.copyfileobj(src, dest)
        result = subprocess.run(command, stdin=subprocess.DEVNULL, stdout=log, stderr=log)
        code = result.returncode
    except Exception:
        log.write(traceback.format_exc().encode())
        code = 1

if out.is_symlink() or out.is_junction() or work.is_symlink() or work.is_junction():
    raise ValueError("Test output redirected")
rejected = []
with zipfile.ZipFile(folder / "results.zip", "x", strict_timestamps=False) as results:
    for item in out.iterdir():
        try:
            if item.is_symlink() or not item.is_file() or item.stat().st_nlink != 1:
                raise ValueError("Expected a regular file")
            results.write(item, item.name)
        except (OSError, ValueError):
            rejected.append(item.name)
if rejected:
    (folder / "rejected").write_text(json.dumps(rejected))
    code = code or 1
(folder / "exit.tmp").write_text(str(code))
(folder / "exit.tmp").rename(folder / "exit")
