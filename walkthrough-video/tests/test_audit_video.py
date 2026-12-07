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

    def test_audit_ffprobe_conditional_repeat_filter_and_blank_chapter_titles(self):
        base_payload = {
            "format": {"duration": "12.0"},
            "streams": [
                {"codec_type": "video", "codec_name": "h264", "width": 1920, "height": 1080, "pix_fmt": "yuv420p"},
                {"codec_type": "audio", "codec_name": "aac", "channels": 2},
            ],
            "chapters": [
                {"start_time": "0.0", "end_time": "6.0", "tags": {"title": "Intro"}},
                {"start_time": "6.0", "end_time": "12.0", "tags": {"title": "Main"}},
            ],
        }

        def run_probe(stderr_text: str, chapters: list[dict] | None = None):
            payload = dict(base_payload)
            if chapters is not None:
                payload["chapters"] = chapters
            fake = subprocess.CompletedProcess(["ffprobe"], 0, stdout=json.dumps(payload), stderr=stderr_text)
            with tempfile.NamedTemporaryFile(suffix=".mp4") as fh:
                with patch.object(self.mod, "run_cmd", return_value=fake):
                    return self.mod.audit_ffprobe(Path(fh.name), expect_soft_cc=False)

        # Ignored warning followed by repeat collapse must not fail
        ignored_repeat = run_probe(
            "[mov,mp4] UDTA parsing failed retrying raw\n"
            "Last message repeated 1 times\n"
        )
        self.assertEqual(ignored_repeat["issues"], [])

        # Real warning followed by repeat collapse must still fail and name the real warning
        real_repeat = run_probe(
            "[mov,mp4] Non-monotonous DTS in output stream\n"
            "Last message repeated 2 times\n"
        )
        self.assertTrue(any("Non-monotonous DTS" in issue for issue in real_repeat["issues"]))
        self.assertTrue(any("Last message repeated 2 times" in issue for issue in real_repeat["issues"]))

        # Standalone repeat line with no preceding ignored warning must fail
        bare_repeat = run_probe("Last message repeated 1 times\n")
        self.assertTrue(any("Last message repeated 1 times" in issue for issue in bare_repeat["issues"]))

        # Blank or whitespace chapter titles must fail as a hard issue
        blank_chapters = run_probe(
            "",
            chapters=[
                {"start_time": "0.0", "end_time": "6.0", "tags": {"title": ""}},
                {"start_time": "6.0", "end_time": "12.0", "tags": {"title": "   "}},
            ],
        )
        self.assertTrue(any("missing title" in issue and "[1, 2]" in issue for issue in blank_chapters["issues"]))

    def test_linear_percentile_matches_numpy_and_singleton_gap(self):
        samples = [0.05, 0.12, 0.4, 1.2, 0.25]
        self.assertAlmostEqual(self.mod.linear_percentile(samples, 50), 0.25, places=6)
        self.assertAlmostEqual(self.mod.linear_percentile(samples, 90), 0.88, places=6)
        self.assertAlmostEqual(self.mod.linear_percentile([0.33], 50), 0.33, places=6)
        self.assertAlmostEqual(self.mod.linear_percentile([0.33], 90), 0.33, places=6)

        if importlib.util.find_spec("numpy") is not None:
            import numpy as np

            for arr in ([0.33], [0.1, 0.4], samples, [0.1, 0.2, 0.3, 0.4]):
                for pct in (25, 50, 90):
                    self.assertAlmostEqual(
                        self.mod.linear_percentile(arr, pct),
                        float(np.percentile(arr, pct)),
                        places=6,
                    )

        # Two cues produce a single inter-cue gap (len(gaps) == 1 must not raise)
        two_cues = [
            {"index": 1, "start": 0.0, "end": 1.5, "duration": 1.5, "lines": ["First cue."], "text": "First cue."},
            {"index": 2, "start": 1.85, "end": 3.4, "duration": 1.55, "lines": ["Second cue."], "text": "Second cue."},
        ]
        report = self.mod.lint_srt(two_cues)
        self.assertEqual(report["issues"], [])
        self.assertEqual(report["pause_p50_s"], 0.35)
        self.assertEqual(report["pause_p90_s"], 0.35)

    def test_srt_preflight_cli_without_video_and_guardrails(self):
        with tempfile.TemporaryDirectory(prefix="audit-preflight-test-") as td:
            tmp = Path(td)
            env = {"PATH": subprocess.os.environ.get("PATH", ""), "HOME": str(tmp / "empty-home")}
            src = tmp / "brief.md"
            src.write_text("Throughput reached 42% faster over 180 seconds.\n", encoding="utf-8")

            good_srt = tmp / "good.srt"
            good_srt.write_text(
                "1\n00:00:00,200 --> 00:00:02,000\nThroughput reached 42% faster.\n\n"
                "2\n00:00:02,300 --> 00:00:04,100\nMeasured over 180 seconds.\n",
                encoding="utf-8",
            )
            out_dir = tmp / "preflight-out"
            proc_ok = subprocess.run(
                [
                    sys.executable, str(SCRIPT_PATH),
                    "--srt", str(good_srt), "--source", str(src),
                    "--out-dir", str(out_dir), "--strict",
                ],
                capture_output=True, text=True, env=env, check=False,
            )
            self.assertEqual(proc_ok.returncode, 0, proc_ok.stderr)
            payload = json.loads(proc_ok.stdout)
            self.assertEqual(payload["mode"], "srt_preflight")
            self.assertIs(payload["video_checked"], False)
            self.assertIs(payload["preflight_pass"], True)
            self.assertNotIn("pass", payload)
            self.assertEqual(payload["unmatched_source_numbers"], [])

            metrics = json.loads((out_dir / "metrics.json").read_text(encoding="utf-8"))
            self.assertIs(metrics["video_checked"], False)
            self.assertIs(metrics["preflight_pass"], True)
            self.assertNotIn("pass", metrics)

            # Hard SRT issue fails --strict with exit code 1
            bad_srt = tmp / "bad.srt"
            bad_srt.write_text(
                "1\n00:00:00,200 --> 00:00:02,200\nCompleted in 180\nseconds total.\n",
                encoding="utf-8",
            )
            proc_fail = subprocess.run(
                [sys.executable, str(SCRIPT_PATH), "--srt", str(bad_srt), "--strict"],
                capture_output=True, text=True, env=env, check=False,
            )
            self.assertEqual(proc_fail.returncode, 1)
            fail_payload = json.loads(proc_fail.stdout)
            self.assertIs(fail_payload["preflight_pass"], False)
            self.assertTrue(fail_payload["hard_issues"])

            # Video-only flags without video exit 2
            for extra in (["--expect-soft-cc"], ["--spotcheck", "1.0"]):
                proc_invalid = subprocess.run(
                    [sys.executable, str(SCRIPT_PATH), "--srt", str(good_srt), *extra],
                    capture_output=True, text=True, env=env, check=False,
                )
                self.assertEqual(proc_invalid.returncode, 2)

            # Neither video nor --srt exits 2
            proc_empty = subprocess.run(
                [sys.executable, str(SCRIPT_PATH)],
                capture_output=True, text=True, env=env, check=False,
            )
            self.assertEqual(proc_empty.returncode, 2)

    @unittest.skipUnless(
        shutil.which("ffmpeg")
        and shutil.which("ffprobe")
        and importlib.util.find_spec("numpy") is not None
        and importlib.util.find_spec("PIL") is not None,
        "ffmpeg/ffprobe, pillow, and numpy required",
    )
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
