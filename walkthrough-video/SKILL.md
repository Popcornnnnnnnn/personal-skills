---
name: walkthrough-video
description: Build narrated, subtitled 1080p walkthrough and explainer videos using whichever rendering, animation, and voice stack best fits the topic. Use when the user asks for a walkthrough video, animated concept explainer, or visual slide-by-slide video explanation.
---

# Walkthrough video

Build visually original 1080p MP4 walkthrough/explainer videos with natural neural voiceover, living motion, strict factual rigor, and clean single-layer subtitles. Put the explanation in the video rather than repeating an essay in chat.

## Workspace & output hygiene

- **Output path:** Write the final `.mp4` to the requested path or the canonical folder in `~/.config/personal-skills/profiles/walkthrough-video/SKILL.md` (default `~/Movies/Walkthroughs/<kebab-case-topic>.mp4` on macOS—never loose `.mp4` files at `~/Movies/` root).
- **Single authoritative file & scratch:** Fold revisions into one `.mp4` per topic. Keep intermediate scripts, clips, previews, and `.srt` backups in `scratch/` until the user explicitly accepts the delivery.
- Deliver with a direct file link (no copy-pasteable player commands like `open -a IINA ...` unless asked).

## 1. Visual direction, stack freedom & motion budget

- **Stack & aesthetic freedom:** Pick whichever stack fits the story (HTML/CSS/SVG/GSAP, Remotion, Manim, Canvas/WebGL/3D, Python graphics, real recordings, generative clips, or hybrid). Vary surfaces deliberately across sections (dark studio for systems, warm editorial for charts/finance, alert styling for security, framed media for demos) rather than repeating one identical card skin.
- **Voice–visual unity:** Show cause-and-effect visuals understandable even on mute. **Never put extra text, side cards, or fine print on screen that the narrator does not talk through.** Keep frames uncrowded (short headlines, hero numbers, concise labels—no prose paragraphs) and avoid empty half-canvas voids.
- **Primary media & demos:** Integrate real official clips/screenshots inside a bounded viewport with smooth phone-readable punch-in zooms (no clipped words or overlapping badges). For audio/voice stories with an official demo, duck the music bed and play a ~2.5–3.5s level-matched excerpt.
- **Anti-freeze motion budget:** Target **`static_seconds_pct <= 35%`** and **`longest_static_streak_s <= 4s`** (at 1 fps) via real data reveals, state highlights, and zooms—ban decorative screensaver clutter (spinning rings, gloss sweeps).
- **Editorial arc & story switches:** Open on concrete stakes in `<= 20s` (no slow metadata title card). Between distinct stories/sub-topics—even within one section—insert an unmistakable **story-switch transition** (visual reset/bumper, surface shift, ~1.0–1.4s breath, subtle sonic separator). Close in `<= 20s` + ~2s calm outro; never narrate collector logs, coverage notes, or raw URL lists.

## 2. Factual, chart & provenance rigor

- **Source fidelity:** Every spoken/on-screen number, unit, currency, date, scope, and qualifier (`reports`, `up to`, `expects`, `early alpha`, etc.) must match source truth—zero invented claims or derived ratios.
- **Phone-readable honest charts:** Never dump microscopic raw benchmark plots; redraw at broadcast scale (or magnify `>= 60%` width) **preserving every higher-performing competitor/leader and true mathematical proportions**. For extreme ratios (e.g., seconds vs. hours), use numeric cards or an explicitly labeled broken/log scale—never misleading stub bars on an unlabeled linear axis. Never show fake `0%`/`0.00s`/`0 MW` placeholders before a reveal.
- **Provenance:** Label recreated UI clips `ILLUSTRATIVE EXAMPLE`, never `"Official Recording"`.

## 3. Voiceover, mix & single-layer subtitles

- **Neural TTS & pacing:** Use a conversational neural voice (never robotic OS `say` while online; fail over to an installed local neural engine if cloud TTS stalls). Synthesize sequentially with extension-safe atomic temps (`<clip>.tmp.mp3`/`.wav`), ~15–20s per-clip connect/idle timeout (not total wall-clock), and duration-vs-text sanity checks. Speak concepts naturally—avoid reciting raw versions (`v0.1.0`), patch lists (`9.3.2 / 9.0.12`), or `CVE-...` IDs unless requested; use phonetic aliases in TTS while keeping clean written tokens (`US$3.9B`, `TLA+`) on screen and in captions.
- **Mix:** Keep natural breathing pauses with a subtle sidechain-ducked ambient bed (no harsh digital silence). Target `-18` to `-16 LUFS`, true peak `<= -1.0 dBTP`.
- **Single-layer captions:** Never mix burned-in and active soft/sidecar tracks. Generate verbatim from speech and lint every cue: `<= 2` lines, `<= 42` chars/line, `<= 84` chars/cue, `1.0–6.5s` duration, `<= 20` chars/sec, clean clause breaks, and zero atomic splits (`3 | seconds`, `US$3.9 | billion`, dates, `CVE-...`, multi-word names).
- **Soft `mov_text` (when requested):** Omit burned-in text, mux one English `mov_text` track (`language=eng`, `title="English"`, `default`) via `-c copy`, pass `-movie_timescale 1000` whenever pairing chapters with `mov_text`, keep `v/a/s` order with `eng` audio metadata, and attach a `.txt` SRT copy for hosts like Notion.

## 4. Phone-first QA, encoding & mandatory audit

- **Safe zone & legibility:** Keep all visuals above the bottom **220px** subtitle zone (`y <= 850px` on 1920×1080), readable at `390px` phone width with WCAG AA contrast (`>= 4.5:1`), and free of overlaps, awkward ID wraps, or `...` truncation.
- **Preflight & encode:** Run zero-dep `python3 scripts/audit_video.py --srt <draft.srt> [--source <brief.md>] --strict` before rendering (probe a fast low-res preview MP4 on calm drafts). Encode 1080p H.264: `-c:v libx264 -pix_fmt yuv420p -profile:v high -c:a aac -b:a 192k -movflags +faststart`.
- **Mandatory post-encode audit:** Run from this skill directory using [scripts/audit_video.py](scripts/audit_video.py):
  ```sh
  uv run --with pillow --with numpy python3 scripts/audit_video.py <video.mp4> --out-dir <audit_dir> [--source <brief.md>] [--expect-soft-cc] [--spotcheck label=12.5,94.0] --strict
  ```
  Visually inspect `sheet-18.jpg`, `sheet-phone-390.jpg` (and any `spotcheck.jpg`/`handoffs.jpg`) before reporting completion.

## 5. Local owner profile

If `~/.config/personal-skills/profiles/walkthrough-video/SKILL.md` exists, read it once at task start for local defaults and durable craft-learning sync rules.
