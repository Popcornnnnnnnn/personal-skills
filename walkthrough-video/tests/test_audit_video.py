"""Offline unit and synthetic-media checks for walkthrough-video/scripts/audit_video.py."""
from __future__ import annotations

import importlib.util
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

SCRIPT_PATH = Path(__file__).resolve().parent.parent / "scripts" / "audit_video.py"


def load_module():
    spec = importlib.util.spec_from_file_location("audit_video", SCRIPT_PATH)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class AuditVideoTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.mod = load_module()

    def test_parse_spotcheck_spec_valid_and_invalid(self):
        parsed = self.mod.parse_spotcheck_spec("intro=1.25, 4.5, outro=7.99", 10.0)
        self.assertEqual(parsed, [("intro", 1.25), ("S02", 4.5), ("outro", 7.99)])

        for bad in ("", "  ", "intro=nan", "inf", "-0.1", "10.01", "=1.0", "1.0,"):
            with self.assertRaises(ValueError, msg=f"expected ValueError for {bad!r}"):
                self.mod.parse_spotcheck_spec(bad, 10.0)

    def test_lint_srt_aligns_duration_floor_and_cps_without_short_exemption(self):
        cues = [
            {"index": 1, "start": 0.0, "end": 0.9, "duration": 0.9, "lines": ["Short cue"], "text": "Short cue"},
            # 16 chars / 0.75s = 21.3 cps (short text <= 18 chars must still warn)
            {"index": 2, "start": 1.2, "end": 1.95, "duration": 0.75, "lines": ["Fast short line!"], "text": "Fast short line!"},
            {"index": 3, "start": 2.2, "end": 4.2, "duration": 2.0, "lines": ["Clean paced caption."], "text": "Clean paced caption."},
        ]
        report = self.mod.lint_srt(cues)
        self.assertEqual(report["issues"], [])
        self.assertEqual(report["cues_under_1_0s"], 2)
        self.assertTrue(any("shorter than 1.0s" in w for w in report["warnings"]))
        self.assertTrue(any("cue 2 fast reading speed" in w for w in report["warnings"]))
        # Existing fields preserved
        for key in ("cue_count", "max_line_chars", "max_cue_chars", "max_cue_duration_s", "max_cps", "cues_over_6_5s"):
            self.assertIn(key, report)

    def test_audit_loudness_enforces_documented_bounds(self):
        def run_with_stderr(stderr_text: str):
            fake = subprocess.CompletedProcess(["ffmpeg"], 0, stdout="", stderr=stderr_text)
            with patch.object(self.mod, "run_cmd", return_value=fake):
                return self.mod.audit_loudness(Path("fixture.mp4"))

        low_lufs = run_with_stderr("I: -20.0 LUFS\nLRA: 4.0 LU\nPeak: -1.5 dBFS\n")
        self.assertTrue(any("-19.0, -16.0" in issue for issue in low_lufs["issues"]))

        high_peak = run_with_stderr("I: -17.5 LUFS\nLRA: 4.0 LU\nPeak: -0.8 dBFS\n")
        self.assertTrue(any("-1.0 dBTP" in issue for issue in high_peak["issues"]))

        passing = run_with_stderr("I: -17.5 LUFS\nLRA: 4.0 LU\nPeak: -1.2 dBFS\n")
        self.assertEqual(passing["issues"], [])

    @unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"), "ffmpeg/ffprobe required")
    def test_synthetic_mp4_default_and_spotcheck_without_owner_profile(self):
        with tempfile.TemporaryDirectory(prefix="audit-video-test-") as td:
            tmp = Path(td)
            video = tmp / "sample.mp4"
            srt = tmp / "sample.srt"
            srt.write_text(
                "1\n00:00:00,200 --> 00:00:01,800\nSynthetic walkthrough beat one.\n\n"
                "2\n00:00:02,000 --> 00:00:03,600\nSynthetic walkthrough beat two.\n",
                encoding="utf-8",
            )
            # 6s 1080p30 moving testsrc2 + stereo tone scaled near -17.5 LUFS
            subprocess.run(
                [
                    "ffmpeg", "-nostdin", "-y", "-v", "error",
                    "-f", "lavfi", "-i", "testsrc2=size=1920x1080:rate=30:duration=6",
                    "-f", "lavfi", "-i", "sine=frequency=440:sample_rate=48000:duration=6,aformat=channel_layouts=stereo,volume=-14.5dB",
                    "-c:v", "libx264", "-pix_fmt", "yuv420p", "-preset", "ultrafast",
                    "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart",
                    str(video),
                ],
                check=True,
            )

            out_default = tmp / "out-default"
            env = {"PATH": subprocess.os.environ.get("PATH", ""), "HOME": str(tmp / "empty-home")}
            proc_default = subprocess.run(
                [sys.executable, str(SCRIPT_PATH), str(video), "--out-dir", str(out_default), "--srt", str(srt)],
                capture_output=True, text=True, env=env, check=False,
            )
            self.assertEqual(proc_default.returncode, 0, proc_default.stderr)
            metrics_default = json.loads((out_default / "metrics.json").read_text(encoding="utf-8"))
            self.assertTrue((out_default / "sheet-18.jpg").is_file())
            self.assertTrue((out_default / "sheet-phone-390.jpg").is_file())
            self.assertNotIn("spotcheck_sheet", metrics_default["visuals"])

            out_spot = tmp / "out-spot"
            proc_spot = subprocess.run(
                [
                    sys.executable, str(SCRIPT_PATH), str(video),
                    "--out-dir", str(out_spot), "--srt", str(srt),
                    "--spotcheck", "open=0.5,mid=3.0,end=5.5",
                ],
                capture_output=True, text=True, env=env, check=False,
            )
            self.assertEqual(proc_spot.returncode, 0, proc_spot.stderr)
            metrics_spot = json.loads((out_spot / "metrics.json").read_text(encoding="utf-8"))
            self.assertTrue((out_spot / "spotcheck.jpg").is_file())
            self.assertEqual(metrics_spot["visuals"]["spotcheck_sheet"], str(out_spot / "spotcheck.jpg"))
            stdout_payload = json.loads(proc_spot.stdout)
            self.assertEqual(stdout_payload["spotcheck_sheet"], str(out_spot / "spotcheck.jpg"))

            # Out-of-range spotcheck fails cleanly with exit code 2
            proc_bad = subprocess.run(
                [
                    sys.executable, str(SCRIPT_PATH), str(video),
                    "--out-dir", str(tmp / "out-bad"), "--srt", str(srt),
                    "--spotcheck", "bad=99.0",
                ],
                capture_output=True, text=True, env=env, check=False,
            )
            self.assertEqual(proc_bad.returncode, 2)


if __name__ == "__main__":
    unittest.main()
