# Tool Prerequisites & Private Configuration

Per-skill external dependencies and private settings layout for `personal-skills`.

## Managing Skills Across Harnesses

[CC Switch](https://github.com/farion1231/cc-switch/blob/main/docs/user-manual/en/3-extensions/3.3-skills.md) manages a main copy of each registered skill and places a link or copy in each selected app's skills folder. With its default storage mode, the main copy is in `~/.cc-switch/skills/`. For packages authored in this repository, link that entry to the checkout and use Git to update the package.

Each harness discovers skills from its own user and project locations. Many also read `~/.agents/skills/` for shared user skills or `.agents/skills/` for project skills. A skill found through one of those paths can be available independently of the CC Switch matrix. An unmanaged entry is a skill CC Switch detected in an app directory that it does not manage. Review its origin before importing it.

## Private Owner Profiles & Settings

- **Private skill profiles:** Store machine-specific destinations, Notion IDs, account names, and local rules in `~/.config/personal-skills/profiles/<skill>/SKILL.md` with owner-only permissions. Fresh installs have no preauthorized accounts, cleanup scopes, or schedules.
- **Adapter settings (`~/.config/personal-skills/settings.json`):** Non-secret adapter routing (keep API keys/secrets in environment variables or macOS Keychain, never in JSON or Git):

| Section | Required values when that adapter is used |
| --- | --- |
| `voice_memo_notion` | Official `origin`; `keychain_account` for Keychain use; optional `keychain_service` and a checked price estimate |
| `saved_content_review.accounts` | Intended `xhs`, `douyin`, and `bilibili` account identities |
| `shop_search` | Configured `shop_research_bin` (pointing to `shop-research-mcp`'s `shop-research` CLI) and optional `neo_url` |

## Per-Skill External Dependencies

- **`council`:** Requires a host that can delegate to Codex, Gemini, Command Code over ACP, and CodeBuddy Code over ACP. In T3 Code, enable the Codex, Antigravity, Command Code (`cmd acp`), and CodeBuddy Code providers. Council defaults to primary (`2x`) reviewers GPT-6.2 Sol and Gemini 4 Neon plus supporting (`1x`) reviewers DeepSeek V4.1 Flash Fast (`deepseek/deepseek-v4.1-flash-fast`) and GLM-5.3 Flash (`glm-5.3-flash`). Each reviewer uses the host’s configured access.
- **`agent-reach`:** Uses the native search tools first. The optional public-web fallback requires the separate Agent Reach CLI. Run `agent-reach channels` to inspect its current capabilities.
- **`google-flow`:** Requires a separately installed **BrowserOS neo** connection and active browser login sessions for `flow.google.com` and `flowmusic.app`. Optional reference-video prep in `google-flow/scripts/flow_video_prep.py` uses `ffmpeg`/`ffprobe` and `uv` (downloading `torch`, `transformers`, `numpy`, `pillow`, and `Depth-Anything-V2` weights on first `depth` run).
- **`iphone-wireless`:** Requires macOS with full Xcode, a pre-signed WebDriverAgent runner with Wi-Fi debugging enabled ("Connect via network" in Xcode), `appium` (`xcuitest` driver), `@wdio/mcp`, and `~/.local/bin/iphone-wireless`.
- **`linkget`:** Requires the local `linkget` CLI (`brew install Popcornnnnnnnn/tap/linkget`) and its runtime tools (`gallery-dl`, `yt-dlp`, `ffmpeg`, `exiftool`, `deno`); full X Articles also require saved `x.com` sessions (`linkget auth x`) or an authenticated BrowserOS neo / Chrome reader.
- **`notion-writing`:** Use an authorized Notion connector for writing. The optional bundled helper supports guarded page trash and restore with its own configured Notion credential.
- **`shop-search`:** Requires `shop-research-mcp` (`shop-research` CLI or MCP server) and a running **BrowserOS neo** loopback MCP connection; no cookies ship in this repository.
- **`voice-memo-notion`:** Needs authorized audio access, Python `requests`, `ffmpeg`/`ffprobe`, and a configured transcription service (local planning vs task-authorized upload).
- **`learn`:** Zero external dependencies for default fast capture (`Record`); optional `jsonschema` only for structured local archive validation (`Review`).
- **[Daily English Review](../automation-skills/daily-english-review/SKILL.md):** Python 3 collector (`english-learning/scripts/collect.py`), optional image generation, authorized Notion connector, and private destination IDs in its profile.
- **`social-publish`:** Includes an offline Xiaohongshu preflight script (`scripts/check_xiaohongshu.py`; optional `--ocr` uses macOS Vision via `swift`).
- **`telegram-digest`:** Requires `tdl` (`brew install telegram-downloader`) and a one-time QR login (`tdl login -T qr`); performs read-only exports under `/tmp/telegram-digest/`.
- **`x-search`:** Python 3 and a SocialData API key (`SOCIALDATA_API_KEY` or macOS Keychain profile).
