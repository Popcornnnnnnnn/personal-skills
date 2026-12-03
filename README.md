# Personal skills

**English** · [简体中文](README.zh-CN.md)

Personal working methods and reusable workflows for coding agents ([MIT License](LICENSE)).
Defaults reflect explicit preferences—BrowserOS neo for web tasks, compact desktop UIs, explicit human authorization, and readback-verified completion—while user requests and project rules always take priority.

```mermaid
flowchart LR
    A["Public Skill Package (SKILL.md + scripts/)"] --> C["Agent Execution (Project Rules Take Priority)"]
    B["Private Local Profile (~/.config/personal-skills/profiles/)"] -->|"Loaded on Demand"| C
```

## Skills (24 Packages)

| Skill | Method |
| --- | --- |
| `agent-auth` | Automate SMS/email OTPs, desktop WeChat quick-login, Keychain TOTP, and Chrome-to-iPhone QR logins under 3-tier guardrails |
| `agent-browser` | Choose direct reading or Neo; preserve login and task-tab boundaries |
| `council` | Get independent perspectives on demand, with optional scoring, a usability guide, and a closing joke when the reviews inspire one |
| `delivery` | Choose a direct push or PR, then validate, handle review findings, and verify delivery |
| `doubao-search` | Query Feishu enterprise knowledge and qualify source verification |
| `google-flow` | Drive Google Flow and Google Flow Music in BrowserOS neo with login, credit, download, and local depth-map prep checks |
| `iphone-wireless` | Drive a physical iPhone over Wi-Fi via `iphone-wireless`, local Appium, and `wdio-mcp` |
| `learn` | Capture lessons into rules, skills, or concise notes with a fast diff-first flow and an optional deep review mode |
| `linkget` | Use the installed CLI's help to choose a command, verify the result, and report recurring problems. |
| `mac-app-replacement` | Replace apps and verify cleanup of confirmed obsolete copies |
| `notes` | Keep a complete canonical source article and preserve human judgment |
| `notion-writing` | Write and file in Notion, and verify authorized whole-page trash or restore |
| `project-audit` | Review a whole project for defects and propose evidence-backed fixes |
| `shop-search` | Search JD, Taobao/Tmall, Xianyu, and SMZDM in parallel via `shop-research-mcp` and BrowserOS neo with top-N SKU verification |
| `social-publish` | Prepare truthful platform-specific launch packages and a pre-publish Notion review gate |
| `telegram-digest` | Export Telegram group/channel transcripts and shared images read-only via `tdl` for cited key-point digests |
| `voice-memo-notion` | Preserve transcript evidence and verify saved recording notes |
| `walkthrough-video` | Render narrated 1080p walkthrough videos with neural TTS, preview checks, and single-layer subtitles |
| `website-study` | Verify the full visitor journey, mouse, trackpad, and keyboard controls, and sound playback and mix from cold arrival on a laptop, then deliver one tested build and iterate to a requested Council score |
| `x-search` | Search public X posts through a configured SocialData account |

## Automation skills

- [Daily English Review](automation-skills/daily-english-review/SKILL.md) reviews the day's English and files the verified lesson.
- [Daily Favorites Processing](automation-skills/daily-favorites-processing/SKILL.md) verifies collection, archives sources, and handles authorized cleanup.

Their scheduled tasks load these entries directly from the repository. Keep these entries out of shared agent skill directories.

## Install & Use

- **Install selectively:** Each folder is a self-contained package (`SKILL.md` + optional scripts/assets). Installing a skill does not install external CLIs, sign into accounts, or enable schedules.
- **Shared delivery defaults:** Install `delivery` and point your harness's global rules to it (`AGENTS.md` / equivalent) rather than duplicating rules.
- **Preserve host manifests:** Keep `SKILL.md` frontmatter (including `disable-model-invocation`) and `agents/openai.yaml` when copying packages.
- **Keep private data out of Git:** Store local destinations, Notion IDs, and adapter config in `~/.config/personal-skills/`. See [docs/SETUP.md](docs/SETUP.md) for per-skill dependencies and `settings.json`.

## Maintenance & Verification

```sh
python3 tools/check_release.py
```

- Authoritative local skills stay symlinked (`~/.cc-switch/skills/<skill>` → this checkout) and sync directly to GitHub after passing release and privacy checks.
- Offline unit tests cover `tests/`, `english-learning/tests/`, `google-flow/scripts/`, `social-publish/tests/`, and `saved-content-review/scripts/` (these do not test live authenticated services).
