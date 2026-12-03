---
name: walkthrough-video
description: Build narrated, subtitled 1080p walkthrough and explainer videos using whichever rendering, animation, and voice stack best fits the topic. Use when the user asks for a walkthrough video, animated concept explainer, or visual slide-by-slide video explanation.
---

# Walkthrough video

Turn concepts, guides, briefs, or workflows into clear, visually original 1080p MP4 walkthrough videos with natural voiceover, living motion, factual rigor, and clean single-layer subtitles. Put the explanation inside the video rather than repeating a long essay in chat.

## Workspace & output hygiene

- **Central output library**: Write the final `.mp4` directly to the requested path (or the canonical folder in `~/.config/personal-skills/profiles/walkthrough-video/SKILL.md`, defaulting to `~/Movies/Walkthroughs/<kebab-case-topic>.mp4` on macOS—never drop loose `.mp4` files at `~/Movies/` root).
- **One unified video per topic**: Fold follow-up revisions into the single authoritative `.mp4` rather than leaving fragment files around.
- **Scratch retention**: Keep intermediate scripts, clips, previews, and `.srt` backups in a dedicated `scratch/` folder while iterating; delete scratch only after the user explicitly accepts the delivered video.
- Deliver with a direct file link (never include copy-pasteable local player commands like `open -a IINA ...` unless asked).

## 1. Creative direction, stack freedom & living motion

- **No fixed technical stack or forced house template**: Choose whichever rendering, animation, and neural voice stack best fits the topic (HTML/CSS/SVG/GSAP, Remotion, Manim, Skia/Canvas/WebGL/3D, Python graphics, real product recordings/demos, generative clips, or hybrid pipelines). Do not lock every video into one rigid visual template, dark dashboard skin, or fixed chrome boilerplate.
- **Intentional aesthetic range & surface variety**: Invent a cohesive visual world suited to the story, with consistent semantic color meaning across scenes. On multi-section briefs, vary surfaces deliberately (e.g., dark studio for systems/architecture, warm editorial paper for documents/finance/charts, alert styling for security, framed media for live demos) so the video never degrades into monotonous identical cards.
- **Show, don't dump slides**: Treat every scene as visual storytelling, not a narrated slide deck. Use purposeful diagrams, visual metaphors, and evolving state transitions that reveal *cause and effect*—so a viewer watching on mute can still follow the story arc. Keep on-screen text sparse (short headlines, hero figures, concise labels—never prose paragraphs) and avoid leaving large blank half-canvas voids waiting for later beats.
- **Primary product footage & audible demos**: When the source links to official product walkthrough clips, UI screenshots, or audio/speech demos, inspect and integrate real primary media inside a bounded stage viewport rather than replacing everything with generic mockups. Use smooth punch-in zooms on dense desktop UIs so phone viewers can read the proof cleanly (without clipping mid-word or overlapping badges onto UI controls), and for audio/voice stories with an official demo, duck the music bed and let viewers hear a short (~2.5–3.5s) level-matched excerpt.
- **Purposeful living motion (quantitative anti-freeze budget)**: Drive continuous visual progression through real data reveals, active state highlights, zooms, and domain-specific visual metaphors—target **`static_seconds_pct <= 35%`** and **`longest_static_streak_s <= 4s`** (at 1 fps) rather than holding charts or cards dead-still for 10–25 seconds. Ban decorative screensaver clutter (spinning rings, full-frame gloss sweeps) and ban unmotivated empty voids.
- **Standalone editorial arc**: Open quickly on concrete stakes (`<= 20s`, never a slow metadata/date title card). Give each meaningful idea dedicated room to land without cramming. Close with a punchy unifying takeaway (`<= 20s` followed by a ~2s calm visual outro settle)—**never** narrate collector logs, coverage notes, or raw URL lists as a closing chapter.

## 2. Factual, chart & provenance rigor

- **Strict source & qualifier fidelity**: Every spoken and on-screen number, unit, currency, date, scope, and source qualifier (`reports`, `up to`, `expects`, `proposed`, `can`, `company-reported`, `early alpha`, etc.) must accurately match the source material. Never invent unstated claims, causal extrapolations, or unstated derived ratios.
- **Phone-readable charts—never drop leaders or fake scales**:
  - **No microscopic raw chart dumps**: Never paste dense multi-model benchmark plots or crowded research slides raw onto the stage where labels shrink below `390px` phone readability. Redraw dense charts natively at broadcast scale (or magnify one focused region at `>= 60%` stage width) **while strictly preserving every higher-performing competitor/leader and exact mathematical proportions**—never omit top contenders when simplifying.
  - **Honest baselines & extreme ratios**: Keep bar baselines and proportions faithful to the data. For extreme ratios where a linear bar cannot be drawn accurately (e.g., seconds vs. hours), use numeric comparison cards or an explicitly labeled broken/log scale—never draw a misleading minimum-width stub bar on an unlabeled linear axis.
  - **Zero false placeholder readings**: Never leave `0%`, `0.00s`, `0 MW`, or misleading mid-count animation numbers displayed under a real metric label before or during a reveal—reveal labels cleanly with their true values.
- **Honest media provenance**: Label recreated UI walkthroughs explicitly as `ILLUSTRATIVE EXAMPLE`. Never label a recreated or simulated clip as an `"Official Recording"`.

## 3. Natural voiceover, audio mix & single-layer subtitles

- **Natural neural voice & conversational pacing**: Use a conversational neural TTS voice (avoid robotic OS `say` unless offline with no neural alternative). Synthesize sequentially with atomic `.tmp` writes and retries so mid-stream timeouts never leave truncated clips. Keep spoken sentences short and conversational; use phonetic spelling in TTS input for acronyms, paths, or symbols while preserving clean written tokens (`US$3.9B`, `CVE-...`, `TLA+`) on screen and in captions.
- **Breathing rhythm & clean sound design**: Leave natural breathing pauses between sentences, topic turns, and chapter transitions—never breathless back-to-back blobs. Mix a subtle, sidechain-ducked ambient studio bed (plus optional light transition accents) so pauses never drop into harsh dead digital silence and music never competes with speech. Target clean broadcast loudness around `-18` to `-16 LUFS` (true peak `<= -1.0 dBTP`).
- **Single-layer broadcast subtitles**: Never combine burned-in captions with an active embedded or sidecar subtitle track. Generate captions verbatim from speech (differing only in phonetic TTS aliases) so qualifiers never drop. Lint every cue to **at most 2 lines**, **`<= 42` characters/line**, **`<= 84` characters/cue**, **`1.0–6.5s` duration** (never lingering 7–9s cues), **`<= 20` characters/second**, clean clause breaks (avoid dangling prepositions/articles at cue ends), and **zero atomic splits** across lines or adjacent cues (never split numbers + units like `3 | seconds`, `US$3.9 | billion`, `4 hours | and 40 minutes`, dates, `CVE-...` identifiers, or multi-word product names).
- **Soft captions (`mov_text`) when requested**: Omit burned-in captions from frames and mux one clean English `mov_text` track (`language=eng`, `title="English"`, `default` disposition) in a clean `-c copy` pass. When pairing MP4 chapters with `mov_text`, pass `-movie_timescale 1000` to prevent 48 kHz chapter-track timescale overflow, keep clean `v/a/s` stream ordering with explicit `eng` audio language metadata, and attach a `.txt` copy of the SRT when uploading to hosts like Notion that do not expose MP4 `mov_text`.

## 4. Phone-first legibility, mandatory QA & encoding

- **Strict bottom safe zone & 390px phone readability**: Keep all visual stage content cleanly above the bottom **220px** subtitle safe zone (`y <= 850px` on 1920×1080) so 2-line captions—burned-in or player-rendered—never cover cards, takeaways, or source credits. Size headlines, body text, and chart labels for an instant scan at `390px` phone width with high contrast (WCAG AA `>= 4.5:1`).
- **Zero overlaps, clipping, or truncation**: Verify across early, mid, and late beats and transitions that no text overruns card borders, no labels or identifiers wrap awkwardly (such as `CVE-2026 / -125615`), no elements collide, and no chapter/navigation pill truncates (`...`).
- **Standard encoding & mandatory post-encode audit**: Encode to widely compatible 1080p H.264 (`-c:v libx264 -pix_fmt yuv420p -profile:v high -c:a aac -b:a 192k -movflags +faststart`). After encoding, run `uv run --with pillow --with numpy python3 scripts/audit_video.py <video.mp4> --out-dir <audit_dir> [--source <brief.md>] [--expect-soft-cc] [--spotcheck label=12.5,94.0] --strict` from this skill directory (using [scripts/audit_video.py](scripts/audit_video.py)) to write `metrics.json`, `sheet-18.jpg`, simulated-CC `sheet-phone-390.jpg`, `handoffs.jpg` (when chaptered), and optional `spotcheck.jpg` for custom beat timestamps—verifying stream/chapter hygiene, broadcast SRT lint, 1-fps motion budget (`<= 35%` static, `<= 4s` streak), bottom 220px safe-zone clearance, loudness, and source-number grounding—then visually inspect both `sheet-18.jpg` and `sheet-phone-390.jpg` (plus any `spotcheck.jpg`) before reporting completion.

## 5. Local owner profile & continuous learning

- If `~/.config/personal-skills/profiles/walkthrough-video/SKILL.md` exists, read it once at task start for local owner defaults and auto-learn sync rules. Persist only durable, reusable craft principles—never one-off topic anecdotes or temporary shortcuts.
