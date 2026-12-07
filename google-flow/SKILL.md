---
name: google-flow
description: "Use Google Flow (video, images, storyboards, custom creative tools) and Google Flow Music (Lyria songs, remixes, stems, music videos, Spaces) through BrowserOS neo with verified login, credit, and download checks."
---

# Google Flow & Google Flow Music

Drive **Google Flow** (`https://flow.google.com/`) for AI video, images, storyboards, characters, and custom tools, and **Google Flow Music** (`https://www.flowmusic.app/`) for Lyria songs, remixes, stems, music videos, and Spaces.

## Routing, safety & preflight

- **BrowserOS neo only:** Operate inside an authenticated BrowserOS neo task-owned tab (`tabs` action `"new"` or `browser.open(...)`). Never install unofficial Playwright/CDP scraper MCPs (`gflow-cli`, `navigator.webdriver` workarounds), export cookies/credentials, or change billing/subscriptions/opt-ins/public visibility without explicit permission.
- **Local profile:** If `~/.config/personal-skills/profiles/google-flow/SKILL.md` exists, read it once for the owner's neo profile, Google account, and credit/privacy preferences (keep local; always verify live credits/models in UI).
- **Verify login & credits:**
  - *Flow:* Check `Account details` for email, plan (`PRO`/`ULTRA`/Free), credits balance, and reset date (switch via `/u/<N>/` or `Account details` -> `Switch account`).
  - *Flow Music:* Check `Settings menu` (`/settings`) for email, tier, and credits (switch via `Log out` + sign in—never `Connect another Google account` unless asked).
  - Hand off login/OAuth (`page_out_of_scope`)/CAPTCHA via `request_human_help` / `await_human_help`.
- Confirm before running large, multi-output (`x2`–`x4`), or high-cost batches.

## Google Flow (`https://flow.google.com/`)

1. Open `New project` (or named project). Workspace includes left nav (`All media`, `Characters`, `Scenes`, `Library`, `Tools`, `Trash`) and right Flow Agent panel (`Agent settings`: `Confirm before generating`, `Image defaults`, `Video defaults`).
2. Configure model before prompting:
   - *Video:* `Omni 1.2 Flash` (default), `Veo 3.1 - Lite` (and active radio options), aspect (`16:9`, `9:16`), outputs (`x1`–`x4`).
   - *Image:* `Nano Banana 2.1` (default), `Nano Banana Pro`, `Nano Banana 2 Lite`, aspect (`16:9`..`9:16`), thinking (`Low`/`Medium`/`High`), outputs (`x1`–`x4`).
   - Attach frames/ingredients via `Add ingredients to the prompt box` or `Add media menu`.
3. Check displayed credit cost before `Start generation`, wait with `waitForSelector`/`waitForText` (no sleep loops), download via BrowserOS neo `download`, and verify non-empty file on disk. Check `More options` -> `Help improve Flow` and `Account details` -> `Visible watermarking` if privacy/clean exports apply.

## Reference-video remake (Depth Map + Omni 1.2 Flash)

Use [scripts/flow_video_prep.py](scripts/flow_video_prep.py) + BrowserOS neo to remake reference clips without triggering live-action/copyright moderation. Confirm intended visual style before the first paid run (don't default to cartoon swaps on editorial/non-character clips).

1. **Inspect & trim `<= 15s`:** Run `python3 scripts/flow_video_prep.py probe <input.mp4>` (`fits_flow_15s`); trim longer clips via `prep`.
2. **Generate local depth video:** Run `uv run scripts/flow_video_prep.py depth <input.mp4> -o <depth.mp4>` (`Depth-Anything-V2` on MPS/CUDA/CPU -> silent H.264 `yuv420p`, near=white, far=black; preserves blocking/camera while stripping faces/watermarks, noting fine facial/finger fidelity is omitted).
3. **Single-character sheets only:** Generate/upload **individual** character turnarounds (e.g., `Nano Banana 2.1` costs `0` video credits; approve first-time upload rights dialog if shown). **Never** attach a multi-person composite group image with depth video—it locks framing to one frontal shot and kills scene cuts.
4. **Attach in strict order (`+` picker):** Upload via BrowserOS neo `upload`. Open `+`, switch to **`Videos` tab first** to attach `<depth.mp4>`, and **verify the prompt footer shows video duration (e.g., `15s` / `15 秒`)** before switching to **`Images`** for single-character sheets (generated images push videos out of "Recent", and submitting without video silently runs an `8s` image-only job).
5. **Prompting:** Bind character swaps by **clothing/visual features**, never screen position (`left`/`right` breaks when actors cross). State that images lock **face/appearance and outfit only** while motion, cuts, framing, lighting, and stage follow the video. Keep prompts concise—heavy negative-rule stacks stiffen motion and trigger validation failures.
6. **Draft-first cost gate, remux & QA:** Report credit cost/balance first; run one `<= 15s` **`360p` (`x1`, ~20 credits)** draft. Download, restore audio (`python3 scripts/flow_video_prep.py remux --video <gen.mp4> --audio-from <orig.mp4> -o <final.mp4>`), and inspect a 6-frame sheet (`python3 scripts/flow_video_prep.py compare --original <orig.mp4> --generated <final.mp4> -o <compare.png>`) before spending credits on remaining clips, **`720p` (60 credits)**, or **`1080p` upscale (+5 credits)**.
7. **Cross-harness fallback:** If this session lacks `browseros-neo` MCP, delegate UI steps to an enabled harness with `browseros-neo` (or connect it)—never fall back to scrapers.

## Google Flow Music (`https://www.flowmusic.app/`)

1. Open `New session` (`/session`) or existing item under `Songs`, `Playlists`, `Music videos`, `Spaces`, or `Projects`.
2. Choose **Producer chat** (attachments up to 40 MB; `Instrument`: `Lyria 3.5` default or `Lyria 3 Pro`; `Ghostwriter`: `Standard`/`Pro`; `Producer`: `Standard`/`Fast`) or **Direct Compose panel** (`Lyrics`/`Instrumental`, `Sound`/`Advanced`, `Details`).
3. Iterate conversationally (edit sections, extend, remix, split stems), optionally create music videos (`/library/videos`) or Spaces (`/library/spaces`), download `MP3`/`WAV`/`M4A`/stems, and verify on disk. Only use `Turntable` (`/turntable`) if asked. Check `/settings` (`Moderate lyrics`, `Visible watermarking`, `After Hours`, `Help improve`) when privacy applies.

## Tab hygiene

Track and close all task-created tabs at completion (`tabs` / `page.close()`), unless kept open for pending human handoff or explicit inspection.
