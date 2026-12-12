---
name: google-flow
description: "Use Google Flow (video, images, storyboards, custom creative tools) and Google Flow Music (Lyria songs, remixes, stems, music videos, Spaces) through BrowserOS neo with verified login, credit, and download checks."
---

# Google Flow & Google Flow Music

## Routing, safety & preflight

- **BrowserOS neo only:** Operate inside an authenticated BrowserOS neo task-owned tab (`tabs` action `"new"` or `browser.open(...)`). Never install unofficial Playwright/CDP scraper MCPs (`gflow-cli`, `navigator.webdriver` workarounds), export cookies/credentials, or change billing/subscriptions/opt-ins/public visibility without explicit permission.
- **Local profile:** If `~/.config/personal-skills/profiles/google-flow/SKILL.md` exists, read it once for the owner's neo profile, Google account, and credit/privacy preferences (keep local; always verify live credits/models in UI).
- **Verify login & credits:**
  - *Flow:* Check `Account details` for email, plan (`PRO`/`ULTRA`/Free), credits balance, and reset date (switch via `/u/<N>/` or `Account details` -> `Switch account`).
  - *Flow Music* (`https://www.flowmusic.app/`): Verify the account, tier and credits in Settings.
  - Hand off login/OAuth (`page_out_of_scope`)/CAPTCHA via `request_human_help` / `await_human_help`.
- Check the live cost before generating. Get user confirmation before large, multi-output (`x2`–`x4`) or high-cost batches. Require permission for uploads and account switches.

## Load only for the requested workflow

- For [reference video](references/reference-video.md), confirm style and report cost and balance before the first paid run. Preview one `360p`, `x1` draft of at most 15 seconds before more clips or higher resolutions.
- For [Flow Music](references/music.md), follow the session, composition, preview and export steps there. Use `Turntable` only on request.

## Google Flow (`https://flow.google.com/`)

1. Open `New project` (or named project). Workspace includes left nav (`All media`, `Characters`, `Scenes`, `Library`, `Tools`, `Trash`) and right Flow Agent panel (`Agent settings`: `Confirm before generating`, `Image defaults`, `Video defaults`).
2. Configure model before prompting:
   - *Video:* `Omni 1.2 Flash` (default), `Veo 3.1 - Lite` (and active radio options), aspect (`16:9`, `9:16`), outputs (`x1`–`x4`).
   - *Image:* `Nano Banana 2.1` (default), `Nano Banana Pro`, `Nano Banana 2 Lite`, aspect (`16:9`..`9:16`), thinking (`Low`/`Medium`/`High`), outputs (`x1`–`x4`).
   - Attach frames/ingredients via `Add ingredients to the prompt box` or `Add media menu`.
3. Check displayed credit cost before `Start generation`, wait with `waitForSelector`/`waitForText` (no sleep loops), download via BrowserOS neo `download`, and verify non-empty file on disk. Check `More options` -> `Help improve Flow` and `Account details` -> `Visible watermarking` if privacy/clean exports apply.

## Tab hygiene

Track and close all task-created tabs at completion (`tabs` / `page.close()`), unless kept open for pending human handoff or explicit inspection.
