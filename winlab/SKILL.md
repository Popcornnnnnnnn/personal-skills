---
name: winlab
description: Run an authorized compatibility or GUI test on the shared physical Windows PC from the controller. Use for Windows hardware tests, not local VMs or routine builds.
---

# WinLab

Use [winlab.py](scripts/winlab.py) via the installed `winlab` command (or run it directly with uv). One command owns the desktop for its duration. Use trusted test inputs only. The job runs without elevation in an existing user profile. It is **not a sandbox**.

```sh
winlab status
winlab run -- node --version
winlab run -i smoke.py -i build.zip -- python smoke.py
```

- Stage only named files. Each arrives by basename in an empty working directory. Use a reviewed archive for a tree. Keep credentials, sessions, production data and untrusted builds off the PC.
- Write evidence as regular files directly under `out/` (`WINLAB_OUT`). Reserve `console.log` for combined stdout/stderr. Results go to a fresh local directory printed on stderr. Use `-o NEW_DIR` to choose it. The CLI verifies transfer before deleting this job's directory and returns the test exit code.
- For GUI tests use one driver for launch, interaction, evidence and teardown. Use Microsoft WinApp CLI with the owned window handle, for example `winapp ui screenshot -w HWND -o out/window.png`. Close only what you started in a finally block. Inspect the screenshot. Do not leave background processes. A task has a one-hour limit.
- Prefer portable builds and per-job dependencies. Leave shared tools intact. Machine changes, persistent installs, account access and reboots require specific authorization. For approved installer tests, inventory changes, uninstall and verify cleanup. Report leftovers. Directory cleanup cannot undo system changes.
- If busy, wait or do other work. After a disconnect, check status before retrying. For **your** completed job only, use `winlab collect JOB_ID` to recover results without rerunning it. If completion is uncertain, reconcile the named task and workspace with the owner. Use `winlab clean JOB_ID` only for your own interrupted upload after the uploader stops, or to finish pending cleanup after checking any retained unsupported files. Never steal a lock or sweep other jobs.

## Controller setup

Use one trusted Unix controller with uv, OpenSSH and a verified SSH host alias. Save only that alias in the owner-only file `~/.config/personal-skills/profiles/winlab/host`. No built-in destination. Windows needs Git Bash as its SSH shell, a signed-in desktop for the same account, task registration rights, and a private `~/WinLab` containing `work/`, `tools/python/` (64-bit Python 3.12+ with pythonw), and `env.sh` adding that Python to PATH. Node under `tools/node/` and WinApp CLI are optional. No resident worker.
