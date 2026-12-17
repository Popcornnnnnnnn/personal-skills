"""Unit tests for walkthrough-video/scripts/mux_video.py."""
from __future__ import annotations

import importlib.util
import json
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch

SCRIPT_PATH = Path(__file__).resolve().parent.parent / "scripts" / "mux_video.py"


def load_module():
    spec = importlib.util.spec_from_file_location("mux_video", SCRIPT_PATH)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class MuxVideoTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.mod = load_module()

    def test_resolve_output_path_guards_movies_root_and_protected_dirs(self):
        with tempfile.TemporaryDirectory() as tmp:
            home = Path(tmp)
            # Valid --topic resolves under ~/Movies/Walkthroughs/<kebab>.mp4
            resolved = self.mod.resolve_output_path(output=None, topic="open-source-guide", home=home)
            self.assertEqual(resolved, (home / "Movies/Walkthroughs/open-source-guide.mp4").resolve())

            # Invalid --topic rejected
            with self.assertRaises(ValueError):
                self.mod.resolve_output_path(output=None, topic="Bad_Topic", home=home)

            # Loose ~/Movies/*.mp4 rejected
            with self.assertRaises(ValueError):
                self.mod.resolve_output_path(output=home / "Movies/loose.mp4", topic=None, home=home)

            # Protected app dirs under ~/Movies rejected
            for folder in ("Apple TV", "Screen Studio", "DaVinci Resolve"):
                with self.assertRaises(ValueError):
                    self.mod.resolve_output_path(output=home / "Movies" / folder / "clip.mp4", topic=None, home=home)

            # Non-kebab inside ~/Movies/Walkthroughs rejected
            with self.assertRaises(ValueError):
                self.mod.resolve_output_path(output=home / "Movies/Walkthroughs/My Video.mp4", topic=None, home=home)

            # Explicit custom path outside ~/Movies allowed if .mp4
            custom = self.mod.resolve_output_path(output=home / "exports/demo.mp4", topic=None, home=home)
            self.assertEqual(custom, (home / "exports/demo.mp4").resolve())

            # Non-mp4 rejected
            with self.assertRaises(ValueError):
                self.mod.resolve_output_path(output=home / "exports/demo.mkv", topic=None, home=home)

    def test_build_ffmpeg_command_canonical_flags_and_stream_order(self):
        cmd = self.mod.build_ffmpeg_command(
            video=Path("in.mp4"),
            audio=Path("mix.wav"),
            srt=Path("subs.srt"),
            chapters=Path("chapters.ffmeta"),
            output=Path("out.mp4"),
        )
        # Verify v/a/s map order
        map_indices = [i for i, tok in enumerate(cmd) if tok == "-map"]
        mapped = [cmd[i + 1] for i in map_indices]
        self.assertEqual(mapped, ["0:v:0", "1:a:0", "2:0"])

        # Verify chapters metadata and movie_timescale 1000
        self.assertIn("-map_chapters", cmd)
        self.assertEqual(cmd[cmd.index("-map_chapters") + 1], "3")
        self.assertIn("-movie_timescale", cmd)
        self.assertEqual(cmd[cmd.index("-movie_timescale") + 1], "1000")

        # Verify H.264 / yuv420p / high / AAC 192k / mov_text / eng / faststart
        for flag, val in (
            ("-c:v", "libx264"),
            ("-pix_fmt", "yuv420p"),
            ("-profile:v", "high"),
            ("-c:a", "aac"),
            ("-b:a", "192k"),
            ("-metadata:s:a:0", "language=eng"),
            ("-c:s", "mov_text"),
            ("-metadata:s:s:0", "language=eng"),
            ("-disposition:s:0", "default"),
            ("-movflags", "+faststart"),
        ):
            self.assertIn(flag, cmd)
            self.assertEqual(cmd[cmd.index(flag) + 1], val)

        # Copy mode skips libx264/aac
        copy_cmd = self.mod.build_ffmpeg_command(
            video=Path("in.mp4"),
            output=Path("out.mp4"),
            copy_video=True,
            copy_audio=True,
        )
        self.assertEqual(copy_cmd[copy_cmd.index("-c:v") + 1], "copy")
        self.assertEqual(copy_cmd[copy_cmd.index("-c:a") + 1], "copy")
        self.assertNotIn("-movie_timescale", copy_cmd)

    def test_mux_and_audit_atomic_replace_and_strict_audit_invocation(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            home = root / "home"
            video = root / "video.mp4"
            srt = root / "subs.srt"
            source = root / "brief.md"
            video.write_bytes(b"fake-video")
            srt.write_text("1\n00:00:00,000 --> 00:00:02,000\nHello world.\n", encoding="utf-8")
            source.write_text("# Brief\n", encoding="utf-8")
            out = self.mod.resolve_output_path(output=None, topic="demo-topic", home=home)
            audit_dir = root / "audit"

            calls: list[list[str]] = []

            def fake_run(cmd: list[str]) -> subprocess.CompletedProcess[str]:
                calls.append(cmd)
                if cmd[0] == "ffmpeg":
                    # Write to atomic temp path at end of ffmpeg command
                    Path(cmd[-1]).write_bytes(b"muxed-mp4")
                    return subprocess.CompletedProcess(cmd, 0, stdout="", stderr="")
                return subprocess.CompletedProcess(cmd, 0, stdout=json.dumps({"pass": True}), stderr="")

            with patch.object(self.mod, "run_process", side_effect=fake_run):
                rc, payload = self.mod.mux_and_audit(
                    video=video,
                    output=out,
                    srt=srt,
                    write_srt_txt=True,
                    audit_dir=audit_dir,
                    source=source,
                    spotcheck="intro=1.0",
                    use_uv=False,
                )

            self.assertEqual(rc, 0)
            self.assertTrue(payload["ok"])
            self.assertEqual(out.read_bytes(), b"muxed-mp4")
            self.assertTrue(out.with_suffix(".srt.txt").is_file())
            self.assertEqual(len(calls), 2)
            self.assertEqual(calls[0][0], "ffmpeg")
            self.assertIn("--expect-soft-cc", calls[1])
            self.assertIn("--strict", calls[1])
            self.assertIn("--source", calls[1])
            self.assertIn("--spotcheck", calls[1])

    def test_mux_failure_cleans_temp_file_and_skips_audit(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            video = root / "video.mp4"
            video.write_bytes(b"fake-video")
            out = root / "out.mp4"

            def fake_fail(cmd: list[str]) -> subprocess.CompletedProcess[str]:
                Path(cmd[-1]).write_bytes(b"partial")
                return subprocess.CompletedProcess(cmd, 1, stdout="", stderr="mux failed")

            with patch.object(self.mod, "run_process", side_effect=fake_fail):
                rc, payload = self.mod.mux_and_audit(video=video, output=out, use_uv=False)

            self.assertEqual(rc, 1)
            self.assertFalse(payload["ok"])
            self.assertEqual(payload["stage"], "mux")
            self.assertFalse(out.exists())
            self.assertEqual(list(root.glob(".*.tmp-*.mp4")), [])


if __name__ == "__main__":
    unittest.main()
