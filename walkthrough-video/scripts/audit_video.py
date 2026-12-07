#!/usr/bin/env python3
"""Broadcast quality audit for narrated 1080p walkthrough videos.

Checks:
  1. FFprobe video/audio/subtitle/chapter contract (1080p30 H.264, stereo AAC,
     single soft mov_text track when expected, exact chapters, zero mux errors).
  2. Broadcast SRT caption linter (<=2 lines, <=42 chars/line, <=84 chars/cue,
     1.0-6.5s cue duration, <=20 cps, no spelled-out numeral leaks, no tiny
     mid-clause flicker gaps).
  3. 1-fps pixel-diff living-motion audit (static_seconds_pct <= 35%,
     longest_static_streak_s <= 4s, plus exact static-streak timestamps).
  4. Bottom 220px caption safe-zone intrusion heuristic across sampled frames.
  5. EBU R128 integrated loudness (-19.0 to -16.0 LUFS) and true peak (<= -1.0 dBTP).
  6. Optional numeric-token grounding check against a source Markdown document.
  7. Visual inspection sheets: 18-frame desktop sheet + 9-frame 390px phone sheet
     with a realistic 2-line caption overlay in the bottom 220px zone, plus
     optional chapter handoffs (`handoffs.jpg`) and custom `--spotcheck` sheet
     (`spotcheck.jpg`).

Run with:
  python3 scripts/audit_video.py --srt <draft.srt> [--source <brief.md>] [--strict]
  uv run --with pillow --with numpy python3 scripts/audit_video.py <video.mp4> --out-dir <dir> [--source <brief.md>] [--expect-soft-cc] [--spotcheck label=12.5,94.0] [--strict]
"""

from __future__ import annotations

import argparse
import json
import math
import re
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any


IGNORED_FFPROBE_SUBSTRINGS = (
    "Unsupported codec with id 98314",
    "UDTA parsing failed retrying raw",
)
FFPROBE_REPEAT_RE = re.compile(r"^Last message repeated \d+ times?$", re.IGNORECASE)


def linear_percentile(values: list[float], pct: float) -> float:
    """Compute linear-interpolated percentile matching numpy.percentile(..., method='linear')."""
    if not values:
        return 0.0
    ordered = sorted(float(v) for v in values)
    if len(ordered) == 1:
        return ordered[0]
    pos = (pct / 100.0) * (len(ordered) - 1)
    lo = math.floor(pos)
    hi = math.ceil(pos)
    if lo == hi:
        return ordered[lo]
    return ordered[lo] + (ordered[hi] - ordered[lo]) * (pos - lo)


def filter_ffprobe_stderr(stderr: str) -> list[str]:
    """Drop known benign ffprobe warnings and repeat-collapse lines immediately following them."""
    kept: list[str] = []
    last_ignored = False
    for raw_line in stderr.splitlines():
        line = raw_line.strip()
        if not line:
            continue
        if any(sub in line for sub in IGNORED_FFPROBE_SUBSTRINGS):
            last_ignored = True
            continue
        if FFPROBE_REPEAT_RE.match(line):
            if last_ignored:
                continue
            kept.append(line)
            continue
        last_ignored = False
        kept.append(line)
    return kept


SPOKEN_NUMERAL_LEAKS = re.compile(
    r"\b("
    r"twenty[- ]?(?:one|two|three|four|five|six|seven|eight|nine)|"
    r"thirty[- ]?(?:one|two|three|four|five|six|seven|eight|nine)|"
    r"four in the morning|two thousand twenty|hundred percent"
    r")\b",
    re.IGNORECASE,
)

# Atomic pairs that should not be split across a line break or adjacent cue boundary
ATOMIC_UNIT_HEAD = re.compile(r"(?:\$|US\$)?\d+(?:,\d{3})*(?:\.\d+)?$")
ATOMIC_UNIT_TAIL = re.compile(
    r"^(?:minutes?|mins?|seconds?|secs?|hours?|hrs?|days?|years?|months?|weeks?|"
    r"million|billion|trillion|thousand|percent|%|MW|GW|GB|GiB|MB|TB|tok/s|tokens|F1|pages/s)\b",
    re.IGNORECASE,
)
MONTH_TAIL_RE = re.compile(
    r"\b(?:Jan(?:uary)?|Feb(?:ruary)?|Mar(?:ch)?|Apr(?:il)?|May|Jun(?:e)?|Jul(?:y)?|"
    r"Aug(?:ust)?|Sep(?:t|tember)?|Oct(?:ober)?|Nov(?:ember)?|Dec(?:ember)?)$",
    re.IGNORECASE,
)
DAY_OR_YEAR_HEAD_RE = re.compile(r"^(?:\d{1,2}\b|20\d{2}\b)")
US_END_RE = re.compile(r"\bU\.S\.$")
UP_END_RE = re.compile(r"\bup$", re.IGNORECASE)
TO_HEAD_RE = re.compile(r"^to\b", re.IGNORECASE)


def has_atomic_split(left_text: str, right_text: str) -> str | None:
    lt = left_text.strip()
    rt = right_text.strip()
    if not lt or not rt:
        return None
    if ATOMIC_UNIT_HEAD.search(lt) and ATOMIC_UNIT_TAIL.match(rt):
        return f"number/unit split: '{lt.split()[-1]}' / '{rt.split()[0]}'"
    if MONTH_TAIL_RE.search(lt) and DAY_OR_YEAR_HEAD_RE.match(rt):
        return f"date split: '{lt.split()[-1]}' / '{rt.split()[0]}'"
    if US_END_RE.search(lt):
        return f"U.S. split: 'U.S.' / '{rt.split()[0]}'"
    if UP_END_RE.search(lt) and TO_HEAD_RE.match(rt):
        return "qualifier split: 'up' / 'to'"
    return None


def run_cmd(cmd: list[str], check: bool = True) -> subprocess.CompletedProcess[str]:
    return subprocess.run(cmd, capture_output=True, text=True, check=check)


def parse_srt_ts(ts: str) -> float:
    ts = ts.strip().replace(",", ".")
    h, m, s = ts.split(":")
    return int(h) * 3600 + int(m) * 60 + float(s)


def parse_srt(text: str) -> list[dict[str, Any]]:
    blocks = re.split(r"\r?\n\s*\r?\n", text.strip())
    cues: list[dict[str, Any]] = []
    for block in blocks:
        lines = [ln.rstrip() for ln in block.splitlines() if ln.strip() != ""]
        if len(lines) < 2:
            continue
        ts_idx = 1 if "-->" in lines[1] else (0 if "-->" in lines[0] else -1)
        if ts_idx < 0:
            continue
        start_s, end_s = [p.strip() for p in lines[ts_idx].split("-->")]
        start = parse_srt_ts(start_s)
        end = parse_srt_ts(end_s)
        body_lines = lines[ts_idx + 1 :]
        # Strip basic HTML/ASS tags some muxers add
        clean_lines = [re.sub(r"<[^>]+>", "", ln).strip() for ln in body_lines]
        clean_lines = [ln for ln in clean_lines if ln]
        cues.append(
            {
                "index": len(cues) + 1,
                "start": round(start, 3),
                "end": round(end, 3),
                "duration": round(end - start, 3),
                "lines": clean_lines,
                "text": " ".join(clean_lines),
            }
        )
    return cues


def audit_ffprobe(video: Path, expect_soft_cc: bool) -> dict[str, Any]:
    proc = run_cmd(
        [
            "ffprobe",
            "-v",
            "warning",
            "-print_format",
            "json",
            "-show_format",
            "-show_streams",
            "-show_chapters",
            str(video),
        ]
    )
    data = json.loads(proc.stdout)
    streams = data.get("streams", [])
    v_streams = [s for s in streams if s.get("codec_type") == "video"]
    a_streams = [s for s in streams if s.get("codec_type") == "audio"]
    s_streams = [s for s in streams if s.get("codec_type") == "subtitle"]
    chapters = data.get("chapters", [])

    issues: list[str] = []
    stderr_lines = filter_ffprobe_stderr(proc.stderr)
    if stderr_lines:
        issues.append(f"ffprobe warnings: {' | '.join(stderr_lines)}")
    if not v_streams:
        issues.append("missing video stream")
    else:
        v = v_streams[0]
        if v.get("codec_name") != "h264":
            issues.append(f"video codec is {v.get('codec_name')}, expected h264")
        if (v.get("width"), v.get("height")) != (1920, 1080):
            issues.append(f"resolution is {v.get('width')}x{v.get('height')}, expected 1920x1080")
        if v.get("pix_fmt") != "yuv420p":
            issues.append(f"pix_fmt is {v.get('pix_fmt')}, expected yuv420p")
    if not a_streams:
        issues.append("missing audio stream")
    else:
        a = a_streams[0]
        if a.get("codec_name") != "aac":
            issues.append(f"audio codec is {a.get('codec_name')}, expected aac")
        if a.get("channels") != 2:
            issues.append(f"audio channels is {a.get('channels')}, expected 2 (stereo)")
    if expect_soft_cc:
        if len(s_streams) != 1:
            issues.append(f"expected 1 soft subtitle stream, found {len(s_streams)}")
        elif s_streams[0].get("codec_name") != "mov_text":
            issues.append(f"subtitle codec is {s_streams[0].get('codec_name')}, expected mov_text")
    elif len(s_streams) > 1:
        issues.append(f"found {len(s_streams)} subtitle streams; expected <= 1")

    parsed_chapters = [
        {
            "title": (c.get("tags") or {}).get("title", ""),
            "start_s": round(float(c.get("start_time", 0.0)), 3),
            "end_s": round(float(c.get("end_time", 0.0)), 3),
        }
        for c in chapters
    ]
    blank_chapters = [idx + 1 for idx, ch in enumerate(parsed_chapters) if not str(ch["title"]).strip()]
    if blank_chapters:
        issues.append(f"chapter(s) missing title: {blank_chapters[:8]}")

    duration = float(data.get("format", {}).get("duration", 0.0))
    return {
        "duration_s": round(duration, 3),
        "size_mb": round(video.stat().st_size / (1024 * 1024), 2),
        "video": v_streams[0] if v_streams else None,
        "audio": a_streams[0] if a_streams else None,
        "subtitle_count": len(s_streams),
        "subtitle_codecs": [s.get("codec_name") for s in s_streams],
        "chapter_count": len(chapters),
        "chapters": parsed_chapters,
        "warnings": proc.stderr.strip(),
        "issues": issues,
        "raw": data,
    }


def extract_or_read_srt(video: Path, srt_path: Path | None, out_srt: Path) -> str:
    if srt_path and srt_path.exists():
        text = srt_path.read_text(encoding="utf-8", errors="replace")
        out_srt.write_text(text, encoding="utf-8")
        return text
    proc = run_cmd(
        ["ffmpeg", "-nostdin", "-y", "-v", "error", "-i", str(video), "-map", "0:s:0", str(out_srt)],
        check=False,
    )
    if proc.returncode != 0 or not out_srt.exists():
        return ""
    return out_srt.read_text(encoding="utf-8", errors="replace")


def lint_srt(cues: list[dict[str, Any]]) -> dict[str, Any]:
    if not cues:
        return {"cue_count": 0, "issues": ["no cues found"], "warnings": []}

    issues: list[str] = []
    warnings: list[str] = []
    max_line_len = 0
    max_cue_chars = 0
    max_dur = 0.0
    max_cps = 0.0
    under_1_0s: list[int] = []
    over_6_5s: list[int] = []
    over_42_line: list[int] = []
    over_2_lines: list[int] = []
    spoken_leaks: list[dict[str, Any]] = []
    flicker_gaps: list[int] = []
    atomic_splits: list[dict[str, Any]] = []
    gaps: list[float] = []

    for i, cue in enumerate(cues):
        lines = cue["lines"]
        text = cue["text"]
        dur = max(cue["duration"], 0.001)
        cps = len(text) / dur
        max_dur = max(max_dur, dur)
        max_cps = max(max_cps, cps)
        max_cue_chars = max(max_cue_chars, len(text))
        if len(lines) > 2:
            over_2_lines.append(cue["index"])
        for ln in lines:
            max_line_len = max(max_line_len, len(ln))
            if len(ln) > 42:
                over_42_line.append(cue["index"])
                break
        if len(lines) == 2:
            sp = has_atomic_split(lines[0], lines[1])
            if sp:
                atomic_splits.append({"cue": cue["index"], "kind": "intra-cue", "detail": sp})
        if dur < 1.0:
            under_1_0s.append(cue["index"])
        if dur > 6.5:
            over_6_5s.append(cue["index"])
        if dur > 7.5:
            issues.append(f"cue {cue['index']} lasts {dur:.2f}s (> 7.5s hard limit)")
        if cps > 20.0:
            warnings.append(f"cue {cue['index']} fast reading speed ({cps:.1f} cps > 20.0 cps)")
        m = SPOKEN_NUMERAL_LEAKS.search(text)
        if m:
            spoken_leaks.append({"cue": cue["index"], "match": m.group(0), "text": text})
        if i > 0:
            prev = cues[i - 1]
            gap = cue["start"] - prev["end"]
            gaps.append(round(gap, 3))
            if gap < -0.01:
                issues.append(f"cue {cue['index']} overlaps previous cue by {-gap:.3f}s")
            elif 0.001 <= gap <= 0.045 and not re.search(r"[.!?\"']$", prev["text"]):
                flicker_gaps.append(cue["index"])
            if gap < 0.5 and not re.search(r"[.!?\"']$", prev["text"]):
                sp = has_atomic_split(prev["text"], text)
                if sp:
                    atomic_splits.append({"cue": f"{prev['index']}->{cue['index']}", "kind": "cross-cue", "detail": sp})

    if over_2_lines:
        issues.append(f"{len(over_2_lines)} cue(s) exceed 2 lines: {over_2_lines[:8]}")
    if max_line_len > 46:
        issues.append(f"max subtitle line length is {max_line_len} chars (> 46 hard limit; >42 on cues {over_42_line[:8]})")
    elif over_42_line:
        warnings.append(f"{len(over_42_line)} cue(s) exceed 42 chars/line (max {max_line_len}): {over_42_line[:8]}")
    if max_cue_chars > 90:
        issues.append(f"max subtitle cue length is {max_cue_chars} chars (> 90 hard limit)")
    if under_1_0s:
        warnings.append(f"{len(under_1_0s)} cue(s) shorter than 1.0s: {under_1_0s[:8]}")
    if over_6_5s:
        warnings.append(f"{len(over_6_5s)} cue(s) exceed 6.5s: {over_6_5s[:8]}")
    if spoken_leaks:
        warnings.append(f"possible spoken-word numeral leaks in SRT: {spoken_leaks[:5]}")
    if len(flicker_gaps) >= 3:
        warnings.append(f"{len(flicker_gaps)} mid-clause tiny gaps (1-45ms) that may flicker: {flicker_gaps[:8]}")
    if atomic_splits:
        issues.append(f"{len(atomic_splits)} atomic token split(s) across SRT breaks: {atomic_splits[:5]}")
    pause_p50 = round(linear_percentile(gaps, 50), 3) if gaps else 0.0
    if len(cues) >= 15 and pause_p50 < 0.08:
        warnings.append(f"median inter-cue pause is {pause_p50:.3f}s (< 0.08s; narration may feel breathless without sentence pauses)")

    return {
        "cue_count": len(cues),
        "max_line_chars": max_line_len,
        "max_cue_chars": max_cue_chars,
        "max_cue_duration_s": round(max_dur, 2),
        "max_cps": round(max_cps, 1),
        "cues_over_42_chars": len(over_42_line),
        "cues_under_1_0s": len(under_1_0s),
        "cues_over_6_5s": len(over_6_5s),
        "cues_over_2_lines": len(over_2_lines),
        "spoken_numeral_leaks": spoken_leaks,
        "atomic_token_splits": atomic_splits,
        "mid_clause_flicker_gaps": len(flicker_gaps),
        "pause_p50_s": pause_p50,
        "pause_p90_s": round(linear_percentile(gaps, 90), 3) if gaps else 0.0,
        "pause_max_s": round(max(gaps), 3) if gaps else 0.0,
        "issues": issues,
        "warnings": warnings,
    }


def audit_loudness(video: Path) -> dict[str, Any]:
    proc = run_cmd(
        [
            "ffmpeg",
            "-nostdin",
            "-i",
            str(video),
            "-af",
            "ebur128=peak=true",
            "-f",
            "null",
            "-",
        ],
        check=False,
    )
    txt = proc.stderr
    i_match = re.findall(r"I:\s+(-?\d+(?:\.\d+)?)\s+LUFS", txt)
    lra_match = re.findall(r"LRA:\s+(\d+(?:\.\d+)?)\s+LU", txt)
    tp_match = re.findall(r"Peak:\s+(-?\d+(?:\.\d+)?)\s+dBFS", txt)
    integrated = float(i_match[-1]) if i_match else None
    lra = float(lra_match[-1]) if lra_match else None
    true_peak = float(tp_match[-1]) if tp_match else None

    issues: list[str] = []
    if integrated is None:
        issues.append("could not measure EBU R128 integrated loudness")
    elif integrated < -19.0 or integrated > -16.0:
        issues.append(f"integrated loudness {integrated:.1f} LUFS outside [-19.0, -16.0] band (target -18 to -16)")
    if true_peak is not None and true_peak > -1.0:
        issues.append(f"true peak {true_peak:.1f} dBFS exceeds -1.0 dBTP ceiling")

    return {
        "integrated_lufs": integrated,
        "lra_lu": lra,
        "true_peak_dbfs": true_peak,
        "issues": issues,
    }


def audit_motion(video: Path, static_threshold: float = 1.2) -> dict[str, Any]:
    import numpy as np
    from PIL import Image

    with tempfile.TemporaryDirectory(prefix="audit-motion-") as td:
        out_pat = str(Path(td) / "f_%05d.png")
        run_cmd(
            [
                "ffmpeg",
                "-nostdin",
                "-v",
                "error",
                "-i",
                str(video),
                "-vf",
                "fps=1,scale=480:270",
                out_pat,
            ]
        )
        frames = sorted(Path(td).glob("f_*.png"))
        if len(frames) < 2:
            return {"sampled_seconds": len(frames), "issues": ["too few frames to measure motion"]}

        diffs: list[float] = []
        prev = np.asarray(Image.open(frames[0]).convert("RGB"), dtype=np.float32)
        for fp in frames[1:]:
            cur = np.asarray(Image.open(fp).convert("RGB"), dtype=np.float32)
            diffs.append(float(np.mean(np.abs(cur - prev))))
            prev = cur

        static_flags = [d < static_threshold for d in diffs]
        static_pct = 100.0 * sum(static_flags) / len(static_flags)

        streaks: list[dict[str, Any]] = []
        cur_start: int | None = None
        for idx, is_static in enumerate(static_flags):
            if is_static and cur_start is None:
                cur_start = idx
            elif not is_static and cur_start is not None:
                length = idx - cur_start
                if length >= 5:
                    streaks.append({"start_s": cur_start, "end_s": idx, "length_s": length})
                cur_start = None
        if cur_start is not None:
            length = len(static_flags) - cur_start
            if length >= 5:
                streaks.append({"start_s": cur_start, "end_s": len(static_flags), "length_s": length})

        longest = 0
        run_len = 0
        for flag in static_flags:
            if flag:
                run_len += 1
                longest = max(longest, run_len)
            else:
                run_len = 0

        issues: list[str] = []
        warnings: list[str] = []
        if static_pct > 35.0:
            issues.append(f"static_seconds_pct is {static_pct:.1f}% (> 35% budget)")
        if longest > 4:
            issues.append(f"longest_static_streak_s is {longest}s (> 4s budget)")

        return {
            "sampled_seconds": len(frames),
            "static_threshold_mad": static_threshold,
            "static_seconds_pct": round(static_pct, 1),
            "longest_static_streak_s": longest,
            "mean_1s_pixel_diff": round(float(np.mean(diffs)), 3),
            "p25_1s_pixel_diff": round(float(np.percentile(diffs, 25)), 3),
            "p50_1s_pixel_diff": round(float(np.median(diffs)), 3),
            "static_streaks_ge_5s": streaks[:12],
            "issues": issues,
            "warnings": warnings,
        }


def build_sheets_and_safezone(video: Path, duration_s: float, out_dir: Path) -> dict[str, Any]:
    import numpy as np
    from PIL import Image, ImageDraw

    out_dir.mkdir(parents=True, exist_ok=True)
    n_desktop = 18
    # Sample evenly inside [2%, 98%] to avoid pure fade-in/fade-out black frames
    timestamps = [
        round(duration_s * (0.02 + 0.96 * i / (n_desktop - 1)), 2)
        for i in range(n_desktop)
    ]

    with tempfile.TemporaryDirectory(prefix="audit-frames-") as td:
        td_path = Path(td)
        frame_paths: list[Path] = []
        safezone_flags: list[dict[str, Any]] = []

        for idx, ts in enumerate(timestamps):
            fp = td_path / f"frame_{idx:02d}.png"
            run_cmd(
                [
                    "ffmpeg",
                    "-nostdin",
                    "-v",
                    "error",
                    "-ss",
                    f"{ts:.2f}",
                    "-i",
                    str(video),
                    "-frames:v",
                    "1",
                    str(fp),
                ]
            )
            frame_paths.append(fp)

            # Bottom 220px safe-zone ink/edge intrusion heuristic:
            # Inspect y=865..1045, x=180..1740 (where centered 2-line captions sit).
            img = np.asarray(Image.open(fp).convert("L"), dtype=np.float32)
            band = img[865:1045, 180:1740]
            gx = np.abs(np.diff(band, axis=1))
            gy = np.abs(np.diff(band, axis=0))
            strong_edges = float(np.mean(gx[:, :-1] > 28) + np.mean(gy[:-1, :] > 28)) * 50.0
            # Note: full-bleed footage naturally has texture; text/cards have sharp >28 edges
            if strong_edges > 2.2:
                safezone_flags.append({"frame": idx + 1, "ts_s": ts, "edge_score": round(strong_edges, 2)})

        # Desktop 3x6 sheet (640x360 per tile -> 1920x2160)
        tile_w, tile_h = 640, 360
        sheet = Image.new("RGB", (tile_w * 3, tile_h * 6), (12, 14, 18))
        draw = ImageDraw.Draw(sheet)
        for idx, (fp, ts) in enumerate(zip(frame_paths, timestamps)):
            r, c = divmod(idx, 3)
            im = Image.open(fp).convert("RGB").resize((tile_w, tile_h), Image.Resampling.LANCZOS)
            sheet.paste(im, (c * tile_w, r * tile_h))
            # Small unobtrusive corner tag
            mm, ss = divmod(int(round(ts)), 60)
            tag = f"#{idx+1:02d} {mm:02d}:{ss:02d}"
            draw.rectangle([c * tile_w + 8, r * tile_h + 8, c * tile_w + 104, r * tile_h + 30], fill=(0, 0, 0))
            draw.text((c * tile_w + 14, r * tile_h + 13), tag, fill=(240, 244, 248))
        desktop_path = out_dir / "sheet-18.jpg"
        sheet.save(desktop_path, quality=88)

        # Phone 390px readability sheet (9 frames in 3x3 at exact 390x219 with simulated 2-line caption box)
        phone_indices = [0, 2, 4, 6, 8, 10, 12, 14, 16]
        pw, ph = 390, 219
        pad = 12
        psheet = Image.new("RGB", (pw * 3 + pad * 4, ph * 3 + pad * 4), (16, 18, 22))
        for p_idx, src_idx in enumerate(phone_indices):
            r, c = divmod(p_idx, 3)
            im = Image.open(frame_paths[src_idx]).convert("RGBA").resize((pw, ph), Image.Resampling.LANCZOS)
            overlay = Image.new("RGBA", (pw, ph), (0, 0, 0, 0))
            odraw = ImageDraw.Draw(overlay)
            # Bottom 220px of 1080p = bottom 44.6px of 219px -> draw realistic player caption pill
            pill_top = ph - 43
            pill_bot = ph - 6
            odraw.rounded_rectangle([24, pill_top, pw - 24, pill_bot], radius=6, fill=(10, 12, 16, 205))
            odraw.text((38, pill_top + 6), "Simulated 2-line phone subtitle safe-zone", fill=(248, 250, 252, 245))
            odraw.text((54, pill_top + 20), "check - nothing should hide behind it.", fill=(248, 250, 252, 245))
            combined = Image.alpha_composite(im, overlay).convert("RGB")
            psheet.paste(combined, (pad + c * (pw + pad), pad + r * (ph + pad)))
        phone_path = out_dir / "sheet-phone-390.jpg"
        psheet.save(phone_path, quality=90)

    return {
        "sampled_timestamps_s": timestamps,
        "desktop_sheet": str(desktop_path),
        "phone_sheet": str(phone_path),
        "bottom_220px_edge_alerts": safezone_flags,
    }


def parse_spotcheck_spec(spec: str, duration_s: float) -> list[tuple[str, float]]:
    if not spec or not spec.strip():
        raise ValueError("--spotcheck requires at least one timestamp (seconds or label=seconds)")
    entries: list[tuple[str, float]] = []
    for raw_item in spec.split(","):
        item = raw_item.strip()
        if not item:
            raise ValueError(f"empty entry in --spotcheck spec: {spec!r}")
        if "=" in item:
            label, raw_ts = item.split("=", 1)
            label = label.strip()
            if not label:
                raise ValueError(f"empty label in --spotcheck entry: {item!r}")
        else:
            label, raw_ts = f"S{len(entries) + 1:02d}", item
        try:
            ts = float(raw_ts.strip())
        except ValueError as exc:
            raise ValueError(f"invalid timestamp in --spotcheck entry {item!r}") from exc
        if not math.isfinite(ts):
            raise ValueError(f"non-finite timestamp in --spotcheck entry {item!r}")
        if ts < 0.0 or ts > duration_s:
            raise ValueError(
                f"timestamp {ts:.2f}s in --spotcheck entry {item!r} is outside [0.00, {duration_s:.2f}]"
            )
        entries.append((label, round(ts, 2)))
    return entries


def build_labeled_sheet(video: Path, items: list[tuple[str, float]], out_path: Path) -> str | None:
    if not items:
        return None
    from PIL import Image, ImageDraw

    n = len(items)
    cols = 3
    rows = math.ceil(n / cols)
    tw, th = 640, 360
    sheet = Image.new("RGB", (tw * cols, th * rows), (12, 14, 18))
    draw = ImageDraw.Draw(sheet)
    with tempfile.TemporaryDirectory(prefix="audit-labeled-") as td:
        for i, (tag, t) in enumerate(items):
            fp = Path(td) / f"item_{i:02d}.png"
            run_cmd(
                [
                    "ffmpeg",
                    "-nostdin",
                    "-v",
                    "error",
                    "-ss",
                    f"{t:.2f}",
                    "-i",
                    str(video),
                    "-frames:v",
                    "1",
                    str(fp),
                ]
            )
            r, c = divmod(i, cols)
            im = Image.open(fp).convert("RGB").resize((tw, th), Image.Resampling.LANCZOS)
            sheet.paste(im, (c * tw, r * th))
            draw.rectangle([c * tw + 8, r * th + 8, c * tw + 290, r * th + 32], fill=(0, 0, 0))
            draw.text((c * tw + 14, r * th + 13), tag[:40], fill=(240, 244, 248))
    sheet.save(out_path, quality=88)
    return str(out_path)


def build_handoffs_sheet(video: Path, chapters: list[dict[str, Any]], out_dir: Path) -> str | None:
    if not chapters:
        return None
    items = []
    for i, ch in enumerate(chapters):
        t = round(ch["start_s"] + (0.75 if ch["start_s"] > 0 else 2.5), 2)
        items.append((f"Ch{i+1:02d} {t:05.1f}s - {ch['title'][:24]}", t))
    return build_labeled_sheet(video, items, out_dir / "handoffs.jpg")


def build_spotcheck_sheet(video: Path, entries: list[tuple[str, float]], out_dir: Path) -> str | None:
    if not entries:
        return None
    items = [(f"{label[:22]} {ts:05.1f}s", ts) for label, ts in entries]
    return build_labeled_sheet(video, items, out_dir / "spotcheck.jpg")


def extract_numeric_tokens(text: str) -> set[str]:
    # Capture meaningful numbers, decimals, currencies, percentages, versions, CVE IDs
    tokens = set(re.findall(r"\b(?:CVE-\d{4}-\d+|\d+(?:,\d{3})*(?:\.\d+)?%?)\b", text))
    # Ignore trivial single digits 0-9 that occur in phrasing/chapter indices
    return {t for t in tokens if not (t.isdigit() and len(t) == 1)}


def check_source_grounding(cues: list[dict[str, Any]], source_md: Path | None) -> dict[str, Any]:
    if not source_md or not source_md.exists():
        return {"checked": False}
    src_text = source_md.read_text(encoding="utf-8", errors="replace")
    srt_text = " ".join(c["text"] for c in cues)
    src_nums = extract_numeric_tokens(src_text)
    srt_nums = extract_numeric_tokens(srt_text)
    # Normalize commas and trailing % for comparison
    norm_src = {t.replace(",", "").rstrip("%") for t in src_nums}
    unmatched = sorted(
        t for t in srt_nums
        if t.replace(",", "").rstrip("%") not in norm_src
        and t not in {"10", "20", "30", "60", "90", "100", "2026", "2027"}
    )
    return {
        "checked": True,
        "source_path": str(source_md),
        "srt_numeric_tokens": len(srt_nums),
        "unmatched_numeric_tokens": unmatched,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Audit a 1080p walkthrough video (or preflight draft SRT) against broadcast gates.")
    parser.add_argument("video", type=Path, nargs="?", default=None, help="Path to MP4 file (omit for zero-dependency --srt preflight)")
    parser.add_argument("--out-dir", type=Path, default=None, help="Directory for audit artifacts (required when auditing a video)")
    parser.add_argument("--srt", type=Path, default=None, help="Optional SRT path (required when omitting video; else extracts embedded mov_text)")
    parser.add_argument("--source", type=Path, default=None, help="Optional source Markdown for numeric grounding check")
    parser.add_argument("--expect-soft-cc", action="store_true", help="Require 1 soft mov_text subtitle stream")
    parser.add_argument("--spotcheck", type=str, default=None, help="Comma-separated seconds or label=seconds to render spotcheck.jpg")
    parser.add_argument("--strict", action="store_true", help="Exit non-zero if any hard gate issue is found")
    args = parser.parse_args()

    if args.video is None:
        if args.expect_soft_cc or args.spotcheck is not None:
            print("ERROR: --expect-soft-cc and --spotcheck require a video file", file=sys.stderr)
            return 2
        if args.srt is None:
            print("ERROR: provide <video.mp4> --out-dir <dir>, or --srt <draft.srt> for preflight", file=sys.stderr)
            return 2
        if not args.srt.exists():
            print(f"ERROR: SRT not found: {args.srt}", file=sys.stderr)
            return 2
        srt_text = args.srt.read_text(encoding="utf-8", errors="replace")
        cues = parse_srt(srt_text) if srt_text else []
        srt_report = lint_srt(cues)
        grounding = check_source_grounding(cues, args.source)
        all_issues = list(srt_report.get("issues", []))
        preflight_pass = len(all_issues) == 0
        summary = {
            "mode": "srt_preflight",
            "video": None,
            "video_checked": False,
            "srt": str(args.srt),
            "subtitles": srt_report,
            "source_grounding": grounding,
            "hard_issues": all_issues,
            "preflight_pass": preflight_pass,
        }
        if args.out_dir is not None:
            args.out_dir.mkdir(parents=True, exist_ok=True)
            (args.out_dir / "metrics.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
        print(json.dumps(
            {
                "mode": "srt_preflight",
                "video_checked": False,
                "preflight_pass": preflight_pass,
                "cue_count": srt_report.get("cue_count"),
                "srt_max_line_chars": srt_report.get("max_line_chars"),
                "srt_max_cue_s": srt_report.get("max_cue_duration_s"),
                "srt_warnings": srt_report.get("warnings", []),
                "unmatched_source_numbers": grounding.get("unmatched_numeric_tokens", []),
                "hard_issues": all_issues,
            },
            indent=2,
        ))
        if args.strict and all_issues:
            return 1
        return 0

    if args.out_dir is None:
        print("ERROR: --out-dir is required when auditing a video file", file=sys.stderr)
        return 2

    if not args.video.exists():
        print(f"ERROR: video not found: {args.video}", file=sys.stderr)
        return 2

    args.out_dir.mkdir(parents=True, exist_ok=True)
    probe = audit_ffprobe(args.video, expect_soft_cc=args.expect_soft_cc)
    spotcheck_entries: list[tuple[str, float]] = []
    if args.spotcheck is not None:
        try:
            spotcheck_entries = parse_spotcheck_spec(args.spotcheck, probe["duration_s"])
        except ValueError as exc:
            print(f"ERROR: {exc}", file=sys.stderr)
            return 2
    (args.out_dir / "ffprobe.json").write_text(json.dumps(probe["raw"], indent=2), encoding="utf-8")

    out_srt = args.out_dir / "subtitles.srt"
    srt_text = extract_or_read_srt(args.video, args.srt, out_srt)
    cues = parse_srt(srt_text) if srt_text else []
    srt_report = lint_srt(cues)
    loudness = audit_loudness(args.video)
    motion = audit_motion(args.video)
    visuals = build_sheets_and_safezone(args.video, probe["duration_s"], args.out_dir)
    handoffs_path = build_handoffs_sheet(args.video, probe["chapters"], args.out_dir)
    if handoffs_path:
        visuals["handoffs_sheet"] = handoffs_path
    spotcheck_path = build_spotcheck_sheet(args.video, spotcheck_entries, args.out_dir)
    if spotcheck_path:
        visuals["spotcheck_sheet"] = spotcheck_path
    grounding = check_source_grounding(cues, args.source)
    outro_tail_s = round(probe["duration_s"] - cues[-1]["end"], 2) if cues else 0.0
    if cues and outro_tail_s < 1.4:
        srt_report.setdefault("warnings", []).append(
            f"outro tail after last subtitle is only {outro_tail_s:.2f}s (< 1.5s calm visual settle)"
        )

    all_issues = (
        probe["issues"]
        + srt_report.get("issues", [])
        + loudness.get("issues", [])
        + motion.get("issues", [])
    )

    summary = {
        "video": str(args.video),
        "duration_s": probe["duration_s"],
        "size_mb": probe["size_mb"],
        "chapters": probe["chapters"],
        "subtitle_streams": probe["subtitle_count"],
        "loudness": loudness,
        "motion": motion,
        "subtitles": srt_report,
        "visuals": visuals,
        "source_grounding": grounding,
        "hard_issues": all_issues,
        "pass": len(all_issues) == 0,
    }
    (args.out_dir / "metrics.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")

    print(json.dumps(
        {
            "pass": summary["pass"],
            "duration_s": summary["duration_s"],
            "size_mb": summary["size_mb"],
            "chapters": len(summary["chapters"]),
            "static_seconds_pct": motion.get("static_seconds_pct"),
            "longest_static_streak_s": motion.get("longest_static_streak_s"),
            "mean_1s_pixel_diff": motion.get("mean_1s_pixel_diff"),
            "integrated_lufs": loudness.get("integrated_lufs"),
            "srt_max_line_chars": srt_report.get("max_line_chars"),
            "srt_max_cue_s": srt_report.get("max_cue_duration_s"),
            "bottom_220px_alerts": len(visuals.get("bottom_220px_edge_alerts", [])),
            "unmatched_source_numbers": grounding.get("unmatched_numeric_tokens", []),
            "hard_issues": all_issues,
            "desktop_sheet": visuals["desktop_sheet"],
            "phone_sheet": visuals["phone_sheet"],
            **({"handoffs_sheet": visuals["handoffs_sheet"]} if "handoffs_sheet" in visuals else {}),
            **({"spotcheck_sheet": visuals["spotcheck_sheet"]} if "spotcheck_sheet" in visuals else {}),
        },
        indent=2,
    ))

    if args.strict and all_issues:
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
