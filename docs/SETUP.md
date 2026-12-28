# Tool Prerequisites & Private Configuration

Per-skill external dependencies and private settings layout for `personal-skills`.

## Managing Skills Across Harnesses

Keep one source directory per skill. Create a direct symlink only in the user-level directories of the clients you choose. Keep project and bot skills with their owners. A shared discovery directory can expose a package to additional clients.

Use `python3 tools/check_release.py --check-links --links-dir <directory>` to detect broken links, unexpected copies or a different checkout. The check skips packages absent from that directory. The maintainer uses a local `agentctl` registry with a stable link directory under `~/.local/share/agentctl/skills/`. You can use another manager or maintain the links yourself.

## Private Owner Profiles & Settings

- **Private skill profiles:** Store machine-specific destinations, Notion IDs, account names, and local rules in `~/.config/personal-skills/profiles/<skill>/SKILL.md` with owner-only permissions. Fresh installs have no preauthorized accounts, cleanup scopes, or schedules.
- **Adapter settings (`~/.config/personal-skills/settings.json`):** Non-secret adapter routing (keep API keys/secrets in environment variables or macOS Keychain, never in JSON or Git):

| Section | Required values when that adapter is used |
| --- | --- |
| `voice_memo_notion` | Official `origin`; `keychain_account` for Keychain use; optional `keychain_service` and a checked price estimate |
| `saved_content_review.accounts` | Intended `xhs`, `douyin`, and `bilibili` account identities |
| `shop_search` | Configured `shop_research_bin` (pointing to `shop-research-mcp`'s `shop-research` CLI) and optional `neo_url` |

## Per-Skill External Dependencies

- **`council`** — Invoke [Council](../council/SKILL.md) explicitly with `$council` and name the models to use. Enable those models in your host. If you give only a count, Council asks which models to use.
- **`google-flow`:** Requires a configured **Chrome** connector and active browser login sessions for `flow.google.com` and `flowmusic.app`. Optional reference-video prep in `google-flow/scripts/flow_video_prep.py` uses `ffmpeg`/`ffprobe` and `uv` (downloading `torch`, `transformers`, `numpy`, `pillow`, and `Depth-Anything-V2` weights on first `depth` run).
- **`iphone-wireless`:** Requires macOS with full Xcode, a pre-signed WebDriverAgent runner with Wi-Fi debugging enabled ("Connect via network" in Xcode), `appium` (`xcuitest` driver), `@wdio/mcp`, and `~/.local/bin/iphone-wireless`.
- **`linkget`:** Requires the local `linkget` CLI (`brew install Popcornnnnnnnn/tap/linkget`) and its runtime tools (`gallery-dl`, `yt-dlp`, `ffmpeg`, `exiftool`, `deno`); full X Articles also require saved `x.com` sessions (`linkget auth x`) or an authenticated Chrome reader.
- **`notion-writing`:** Use an authorized Notion connector for writing. The optional bundled helper supports guarded page trash and restore with its own configured Notion credential.
- **`read-sources`** uses Python 3.10+ and whichever authorized readers are installed. For a terminal report run `./read-sources/scripts/doctor.py doctor` with `uv` for Rich, or use `python3 read-sources/scripts/doctor.py doctor --json` without dependencies. Optionally symlink the script to `read-sources` on PATH. Only `--live` probes public content.
- **`shop-search`:** Use authenticated Chrome for read-only checks. Only use the optional CLI when its own browser transport is installed and verified.
- **`voice-memo-notion`:** Needs authorized audio access, Python `requests`, `ffmpeg`/`ffprobe`, and a configured transcription service (local planning vs task-authorized upload).
- **`learn`:** Zero external dependencies for default fast capture (`Record`); optional `jsonschema` only for structured local archive validation (`Review`).
- **`social-publish`:** Includes an offline Xiaohongshu preflight script (`scripts/check_xiaohongshu.py`; optional `--ocr` uses macOS Vision via `swift`).
- **`telegram-digest`:** Requires `tdl` (`brew install telegram-downloader`) and a one-time QR login (`tdl login -T qr`); performs read-only exports under `/tmp/telegram-digest/`.
- **`whatsapp`:** Manual-only (`disable-model-invocation: true` and `allow_implicit_invocation: false`). Requires `wacli` (`brew install openclaw/tap/wacli`) and a one-time device link (`wacli auth` or `wacli auth --phone`); stores local SQLite/FTS5 state in `~/.wacli/`.
- **`x-search`:** Python 3 and a SocialData API key (`SOCIALDATA_API_KEY` or macOS Keychain profile).
