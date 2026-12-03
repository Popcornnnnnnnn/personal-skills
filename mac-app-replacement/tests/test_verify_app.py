"""Offline unit tests for mac-app-replacement/scripts/verify_app.py using fictional fixtures."""
from __future__ import annotations

import importlib.util
import json
import os
from pathlib import Path
import plistlib
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

SCRIPT_PATH = Path(__file__).resolve().parent.parent / "scripts" / "verify_app.py"


def load_module():
    spec = importlib.util.spec_from_file_location("verify_app", SCRIPT_PATH)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def make_fixture_app(
    parent: Path,
    app_name: str,
    bundle_id: str = "com.example.fixture",
    version: str = "1.2.3",
    build: str = "42",
    executable_name: str = "Fixture App",
    create_executable: bool = True,
) -> Path:
    app = parent / app_name
    contents = app / "Contents"
    macos = contents / "MacOS"
    macos.mkdir(parents=True, exist_ok=True)
    plist = {
        "CFBundleIdentifier": bundle_id,
        "CFBundleName": "Fixture App",
        "CFBundleShortVersionString": version,
        "CFBundleVersion": build,
        "CFBundleExecutable": executable_name,
        "XSecretNonAllowlisted": "should-not-echo",
    }
    with (contents / "Info.plist").open("wb") as handle:
        plistlib.dump(plist, handle)
    if create_executable:
        exe = macos / executable_name
        exe.write_text("#!/bin/sh\nexit 0\n", encoding="utf-8")
        os.chmod(exe, 0o755)
    return app


class VerifyAppTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.mod = load_module()

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(prefix="verify-app-test-")
        self.root = Path(self.tmp.name)
        self.addCleanup(self.tmp.cleanup)

    def test_valid_bundle_with_spaces_and_allowlisted_metadata(self):
        app = make_fixture_app(self.root / "My Apps", "Sample Tool.app")
        meta = self.mod.read_bundle_metadata(app)
        self.assertEqual(meta["status"], "passed")
        self.assertEqual(meta["metadata"]["CFBundleIdentifier"], "com.example.fixture")
        self.assertEqual(meta["metadata"]["CFBundleShortVersionString"], "1.2.3")
        self.assertNotIn("XSecretNonAllowlisted", meta["metadata"])
        self.assertTrue(meta["executable_exists"])

    def test_malformed_and_missing_bundles_fail_cleanly(self):
        missing = self.mod.verify_app(self.root / "DoesNotExist.app")
        self.assertFalse(missing["ok"])
        self.assertEqual(missing["bundle"]["status"], "failed")

        bad_app = self.root / "Broken.app"
        (bad_app / "Contents").mkdir(parents=True)
        (bad_app / "Contents" / "Info.plist").write_text("not-valid-plist", encoding="utf-8")
        malformed = self.mod.verify_app(bad_app)
        self.assertFalse(malformed["ok"])
        self.assertIn("Malformed Info.plist", malformed["bundle"]["error"])

    def test_explicit_scan_dir_duplicates_and_skipped_paths(self):
        install_dir = self.root / "Install Dir"
        build_dir = self.root / "Build Outputs"
        app = make_fixture_app(install_dir, "Sample Tool.app", version="2.0.0")
        old_copy = make_fixture_app(build_dir, "Old Sample Tool.app", version="1.0.0")
        make_fixture_app(build_dir, "Other App.app", bundle_id="com.example.other")

        scan = self.mod.scan_explicit_dirs(
            app,
            "com.example.fixture",
            [install_dir, build_dir, self.root / "Missing Dir"],
        )
        self.assertEqual(scan["status"], "incomplete")
        self.assertEqual(len(scan["duplicates"]), 1)
        self.assertEqual(scan["duplicates"][0]["path"], str(old_copy.resolve()))
        self.assertEqual(len(scan["skipped_paths"]), 1)
        self.assertEqual(scan["skipped_paths"][0]["reason"], "does not exist")

    def test_codesign_and_process_unavailable_vs_failed_separation(self):
        app = make_fixture_app(self.root, "Sample Tool.app")
        exe = str((app / "Contents/MacOS/Fixture App").resolve())

        with patch.object(self.mod.shutil, "which", return_value=None):
            cs_unavail = self.mod.check_codesign(app)
            ps_unavail = self.mod.check_running_processes(exe)
        self.assertEqual(cs_unavail["status"], "unavailable")
        self.assertEqual(ps_unavail["status"], "unavailable")

        def fake_codesign_run(cmd, **kwargs):
            if "--verify" in cmd:
                return subprocess.CompletedProcess(cmd, 0, stdout="", stderr="")
            return subprocess.CompletedProcess(
                cmd,
                0,
                stdout="",
                stderr="Identifier=com.example.fixture\nTeamIdentifier=ABC123XYZ\nAuthority=Developer ID Application: Fixture\n",
            )

        with patch.object(self.mod.shutil, "which", return_value="/usr/bin/codesign"), patch.object(
            self.mod.subprocess, "run", side_effect=fake_codesign_run
        ):
            cs_pass = self.mod.check_codesign(app)
        self.assertEqual(cs_pass["status"], "passed")
        self.assertEqual(cs_pass["details"]["TeamIdentifier"], "ABC123XYZ")

        fake_ps = subprocess.CompletedProcess(
            ["ps"],
            0,
            stdout=f" 101 {exe}\n 202 /tmp/stale/Contents/MacOS/Fixture App\n",
            stderr="",
        )
        with patch.object(self.mod.shutil, "which", return_value="/bin/ps"), patch.object(
            self.mod.subprocess, "run", return_value=fake_ps
        ):
            ps_out = self.mod.check_running_processes(exe)
        self.assertEqual(ps_out["status"], "passed")
        self.assertEqual(len(ps_out["matching_installed"]), 1)
        self.assertEqual(len(ps_out["other_same_executable_name"]), 1)

    def test_cli_runs_without_owner_profile(self):
        app = make_fixture_app(self.root, "Sample Tool.app")
        env = {"PATH": os.environ.get("PATH", ""), "HOME": str(self.root / "empty-home")}
        proc = subprocess.run(
            [sys.executable, str(SCRIPT_PATH), str(app), "--json"],
            capture_output=True,
            text=True,
            env=env,
            check=False,
        )
        payload = json.loads(proc.stdout)
        self.assertEqual(payload["bundle"]["status"], "passed")
        self.assertEqual(payload["duplicate_scan"]["status"], "not_requested")


if __name__ == "__main__":
    unittest.main()
