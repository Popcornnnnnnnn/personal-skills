#!/usr/bin/env python3
"""Canonical walkthrough MP4 muxer with path guard and automatic strict audit."""
from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
from typing import Any

KEBAB_STEM_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
PROTECTED_MOVIES_DIRS = {"Apple TV", "TV", "Screen Studio", "DaVinci Resolve"}
AUDIT_SCRIPT = Path(__file__).resolve().parent / "audit_video.py"


def default_walkthroughs_dir(home: Path | None = None) -> Path:
    base = (home or Path.home()).expanduser().resolve()
    return base / "Movies" / "Walkthroughs"


def resolve_output_path(
    *,
    output: Path | None,
    topic: str | None,
    home: Path | None = None,
) -> Path:
    """Resolve and validate the target MP4 output path against ~/Movies hygiene rules."""
    if bool(output) == bool(topic):
        raise ValueError("Specify exactly one of --output or --topic")

    base_home = (home or Path.home()).expanduser().resolve()
    movies_dir = (base_home / "Movies").resolve()
    walkthroughs_dir = (movies_dir / "Walkthroughs").resolve()

    if topic is not None:
        slug = topic.strip()
        if not KEBAB_STEM_RE.match(slug):
            raise ValueError(
                f"--topic must be kebab-case (a-z, 0-9, hyphens), got: {topic!r}"
            )
        return walkthroughs_dir / f"{slug}.mp4"

    assert output is not None
    resolved = output.expanduser().resolve()
    if resolved.suffix.lower() != ".mp4":
        raise ValueError(f"Output path must end with .mp4, got: {resolved}")

    if resolved.parent == movies_dir:
        raise ValueError(
            f"Refusing to write loose MP4 directly in ~/Movies/ root ({resolved}); "
            f"use {walkthroughs_dir}/<kebab-case-topic>.mp4 or --topic"
        )

    if resolved.is_relative_to(movies_dir):
        top_child = resolved.relative_to(movies_dir).parts[0]
        if top_child in PROTECTED_MOVIES_DIRS:
            raise ValueError(
                f"Refusing to write inside protected ~/Movies/{top_child}/ directory"
            )

    if resolved.parent == walkthroughs_dir and not KEBAB_STEM_RE.match(resolved.stem):
        raise ValueError(
            f"Files in ~/Movies/Walkthroughs/ must use kebab-case filenames, got: {resolved.name!r}"
        )

    return resolved


def build_ffmpeg_command(
    *,
    video: Path,
    output: Path,
    audio: Path | None = None,
    srt: Path | None = None,
    chapters: Path | None = None,
    copy_video: bool = False,
    copy_audio: bool = False,
    crf: int = 18,
    preset: str = "medium",
    audio_bitrate: str = "192k",
    audio_lang: str = "eng",
    sub_lang: str = "eng",
    sub_title: str = "English",
) -> list[str]:
    """Build the canonical H.264/AAC/chapters/mov_text ffmpeg mux command in v/a/s order."""
    cmd: list[str] = ["ffmpeg", "-y", "-i", str(video)]
    next_idx = 1

    audio_idx = 0
    if audio is not None:
        cmd.extend(["-i", str(audio)])
        audio_idx = next_idx
        next_idx += 1

    srt_idx: int | None = None
    if srt is not None:
        cmd.extend(["-i", str(srt)])
        srt_idx = next_idx
        next_idx += 1

    chapters_idx: int | None = None
    if chapters is not None:
        cmd.extend(["-i", str(chapters)])
        chapters_idx = next_idx
        next_idx += 1

    # Explicit v/a/s stream order
    cmd.extend(["-map", "0:v:0", "-map", f"{audio_idx}:a:0"])
    if srt_idx is not None:
        cmd.extend(["-map", f"{srt_idx}:0"])
    if chapters_idx is not None:
        cmd.extend(["-map_metadata", str(chapters_idx), "-map_chapters", str(chapters_idx)])

    # Video codec
    if copy_video:
        cmd.extend(["-c:v", "copy"])
    else:
        cmd.extend(
            [
                "-c:v",
                "libx264",
                "-pix_fmt",
                "yuv420p",
                "-profile:v",
                "high",
                "-crf",
                str(crf),
                "-preset",
                preset,
            ]
        )

    # Audio codec + language metadata
    if copy_audio:
        cmd.extend(["-c:a", "copy"])
    else:
        cmd.extend(["-c:a", "aac", "-b:a", audio_bitrate])
    cmd.extend(["-metadata:s:a:0", f"language={audio_lang}"])

    # Soft mov_text subtitle track
    if srt_idx is not None:
        cmd.extend(
            [
                "-c:s",
                "mov_text",
                "-metadata:s:s:0",
                f"language={sub_lang}",
                "-metadata:s:s:0",
                f"title={sub_title}",
                "-disposition:s:0",
                "default",
            ]
        )

    # Pair chapters with movie_timescale 1000 so QuickTime/AVFoundation chapter + mov_text timing stay aligned
    if chapters_idx is not None:
        cmd.extend(["-movie_timescale", "1000"])

    cmd.extend(["-movflags", "+faststart", str(output)])
    return cmd


def build_audit_command(
    *,
    video: Path,
    audit_dir: Path,
    expect_soft_cc: bool,
    source: Path | None = None,
    spotcheck: str | None = None,
    use_uv: bool | None = None,
) -> list[str]:
    """Build the strict post-encode audit_video.py command."""
    if use_uv is None:
        use_uv = shutil.which("uv") is not None
    if use_uv:
        cmd = ["uv", "run", "--with", "pillow", "--with", "numpy", "python3", str(AUDIT_SCRIPT)]
    else:
        cmd = [sys.executable, str(AUDIT_SCRIPT)]

    cmd.extend([str(video), "--out-dir", str(audit_dir)])
    if source is not None:
        cmd.extend(["--source", str(source)])
    if expect_soft_cc:
        cmd.append("--expect-soft-cc")
    if spotcheck:
        cmd.extend(["--spotcheck", spotcheck])
    cmd.append("--strict")
    return cmd


def run_process(cmd: list[str]) -> subprocess.CompletedProcess[str]:
    return subprocess.run(cmd, capture_output=True, text=True)


def mux_and_audit(
    *,
    video: Path,
    output: Path,
    audio: Path | None = None,
    srt: Path | None = None,
    chapters: Path | None = None,
    copy_video: bool = False,
    copy_audio: bool = False,
    crf: int = 18,
    preset: str = "medium",
    audio_bitrate: str = "192k",
    audio_lang: str = "eng",
    sub_lang: str = "eng",
    sub_title: str = "English",
    write_srt_txt: bool = False,
    audit_dir: Path | None = None,
    source: Path | None = None,
    spotcheck: str | None = None,
    skip_audit: bool = False,
    dry_run: bool = False,
    use_uv: bool | None = None,
) -> tuple[int, dict[str, Any]]:
    """Run canonical mux into atomic temp file, promote on success, and run strict audit."""
    for label, path in (("video", video), ("audio", audio), ("srt", srt), ("chapters", chapters), ("source", source)):
        if path is not None and not path.is_file():
            raise FileNotFoundError(f"Missing {label} file: {path}")

    final_output = output
    tmp_output = final_output.parent / f".{final_output.stem}.tmp-{os.getpid()}.mp4"
    ffmpeg_cmd = build_ffmpeg_command(
        video=video,
        output=final_output if dry_run else tmp_output,
        audio=audio,
        srt=srt,
        chapters=chapters,
        copy_video=copy_video,
        copy_audio=copy_audio,
        crf=crf,
        preset=preset,
        audio_bitrate=audio_bitrate,
        audio_lang=audio_lang,
        sub_lang=sub_lang,
        sub_title=sub_title,
    )

    resolved_audit_dir = audit_dir or (final_output.parent / "scratch" / f"audit-{final_output.stem}")
    audit_cmd = None
    if not skip_audit:
        audit_cmd = build_audit_command(
            video=final_output,
            audit_dir=resolved_audit_dir,
            expect_soft_cc=srt is not None,
            source=source,
            spotcheck=spotcheck,
            use_uv=use_uv,
        )

    srt_txt_path = final_output.with_suffix(".srt.txt") if (write_srt_txt and srt is not None) else None

    if dry_run:
        return 0, {
            "dry_run": True,
            "output": str(final_output),
            "ffmpeg_cmd": ffmpeg_cmd,
            "audit_cmd": audit_cmd,
            "srt_txt": str(srt_txt_path) if srt_txt_path else None,
        }

    final_output.parent.mkdir(parents=True, exist_ok=True)
    try:
        proc = run_process(ffmpeg_cmd)
        if proc.returncode != 0:
            return proc.returncode, {
                "ok": False,
                "stage": "mux",
                "output": str(final_output),
                "returncode": proc.returncode,
                "stderr_tail": (proc.stderr or "").strip().splitlines()[-15:],
            }
        os.replace(tmp_output, final_output)
    finally:
        if tmp_output.exists():
            tmp_output.unlink(missing_ok=True)

    if srt_txt_path is not None and srt is not None:
        srt_txt_path.write_text(srt.read_text(encoding="utf-8"), encoding="utf-8")

    result: dict[str, Any] = {
        "ok": True,
        "output": str(final_output),
        "soft_cc": srt is not None,
        "chapters": chapters is not None,
        "srt_txt": str(srt_txt_path) if srt_txt_path else None,
    }

    if audit_cmd is not None:
        audit_proc = run_process(audit_cmd)
        audit_payload: Any = None
        stdout = (audit_proc.stdout or "").strip()
        if stdout:
            try:
                audit_payload = json.loads(stdout)
            except json.JSONDecodeError:
                audit_payload = stdout
        result["audit_dir"] = str(resolved_audit_dir)
        result["audit_returncode"] = audit_proc.returncode
        result["audit"] = audit_payload
        if audit_proc.returncode != 0:
            result["ok"] = False
            result["stage"] = "audit"
            if audit_proc.stderr:
                result["audit_stderr_tail"] = audit_proc.stderr.strip().splitlines()[-10:]
            return audit_proc.returncode, result

    return 0, result


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Mux canonical 1080p H.264/AAC/chapters/mov_text walkthrough MP4 and run audit_video.py --strict."
    )
    parser.add_argument("--video", type=Path, required=True, help="Input video file.")
    parser.add_argument("--audio", type=Path, default=None, help="Optional separate mixed audio file.")
    parser.add_argument("--srt", type=Path, default=None, help="Optional English SRT file to mux as soft mov_text.")
    parser.add_argument("--chapters", type=Path, default=None, help="Optional FFMETADATA chapter file.")
    out_group = parser.add_mutually_exclusive_group(required=True)
    out_group.add_argument("--topic", help="Kebab-case topic slug -> ~/Movies/Walkthroughs/<topic>.mp4.")
    out_group.add_argument("--output", type=Path, help="Explicit output .mp4 path (blocks loose ~/Movies/ root).")
    parser.add_argument("--copy-video", action="store_true", help="Stream-copy video (-c:v copy) instead of re-encoding H.264.")
    parser.add_argument("--copy-audio", action="store_true", help="Stream-copy audio (-c:a copy) instead of encoding AAC 192k.")
    parser.add_argument("--crf", type=int, default=18, help="x264 CRF when encoding video (default: 18).")
    parser.add_argument("--preset", default="medium", help="x264 preset when encoding video (default: medium).")
    parser.add_argument("--audio-bitrate", default="192k", help="AAC bitrate when encoding audio (default: 192k).")
    parser.add_argument("--audio-lang", default="eng", help="Audio stream language tag (default: eng).")
    parser.add_argument("--sub-lang", default="eng", help="Subtitle stream language tag (default: eng).")
    parser.add_argument("--sub-title", default="English", help="Subtitle stream title tag (default: English).")
    parser.add_argument("--write-srt-txt", action="store_true", help="Also write a sibling .srt.txt copy for Notion hosts.")
    parser.add_argument("--audit-dir", type=Path, default=None, help="Output directory for audit_video.py sheets and metrics.")
    parser.add_argument("--source", type=Path, default=None, help="Source brief markdown forwarded to audit_video.py.")
    parser.add_argument("--spotcheck", default=None, help="Spotcheck timestamps forwarded to audit_video.py.")
    parser.add_argument("--skip-audit", action="store_true", help="Skip automatic post-encode audit_video.py --strict.")
    parser.add_argument("--dry-run", action="store_true", help="Print resolved path and planned commands without running.")
    parser.add_argument("--home", type=Path, default=None, help="Override home directory for ~/Movies path checks.")
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    try:
        output = resolve_output_path(output=args.output, topic=args.topic, home=args.home)
        rc, payload = mux_and_audit(
            video=args.video,
            output=output,
            audio=args.audio,
            srt=args.srt,
            chapters=args.chapters,
            copy_video=args.copy_video,
            copy_audio=args.copy_audio,
            crf=args.crf,
            preset=args.preset,
            audio_bitrate=args.audio_bitrate,
            audio_lang=args.audio_lang,
            sub_lang=args.sub_lang,
            sub_title=args.sub_title,
            write_srt_txt=args.write_srt_txt,
            audit_dir=args.audit_dir,
            source=args.source,
            spotcheck=args.spotcheck,
            skip_audit=args.skip_audit,
            dry_run=args.dry_run,
        )
    except (ValueError, FileNotFoundError) as exc:
        print(json.dumps({"ok": False, "error": str(exc)}, indent=2), file=sys.stderr)
        return 2

    print(json.dumps(payload, indent=2))
    return rc


if __name__ == "__main__":
    raise SystemExit(main())
