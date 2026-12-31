# Personal skills

**English** · [简体中文](README.zh-CN.md)

Personal working methods and reusable workflows for coding agents ([MIT License](LICENSE)).
Defaults reflect explicit preferences—Chrome for web tasks, compact desktop UIs, explicit human authorization, and readback-verified completion—while user requests and project rules always take priority.

```mermaid
flowchart LR
    A["Public Skill Package (SKILL.md + scripts/)"] --> C["Agent Execution (Project Rules Take Priority)"]
    B["Private Local Profile (~/.config/personal-skills/profiles/)"] -->|"Loaded on Demand"| C
```

## Install with your AI agent

Pick the skills you want and let **Claude Code, Codex, Cursor, or any coding agent** install them cleanly (preserving `SKILL.md` frontmatter and setting up any local profile under `~/.config/personal-skills/`):

```text
Inspect https://github.com/Popcornnnnnnnn/personal-skills and docs/SETUP.md. Ask me which skills I want to install, install only those into my agent's skills directory (keeping automation-skills out of shared skill dirs and preserving SKILL.md frontmatter), and help me configure any required local profile under ~/.config/personal-skills/ if needed.
```

## Skills

| Skill | Method |
| --- | --- |
| `catch-up` | Recover the goal, verify live state, rename the thread even if manually titled, drop and settle obsolete work, or modernize and summarize remaining work in 15 seconds |
| `council` | Explicitly request an independent panel review with the models you choose. Council asks for missing lineup details. |
| `delivery` | Choose a direct push or PR, then validate, handle review findings, verify delivery, and credit the writing harness and model |
| `full-send` | On "full send", or when your standing rules make it the default, autonomously implement, prove directly, review, watch CI, and complete delivery/merge within safety gates |
| `google-flow` | Drive Google Flow and Google Flow Music in Chrome with login, credit, download, and local depth-map prep checks |
| `iphone-wireless` | Control a real iPhone over Wi-Fi with Appium, flat session arguments and manual permission handling |
| `learn` | Capture lessons into rules, skills, or concise notes with a fast diff-first flow and an optional deep review mode |
| `linkget` | Download media, archive articles offline and process local files |
| `mac-app` | Replace apps and verify cleanup of confirmed obsolete copies |
| `notion-writing` | Write and file in Notion, and verify authorized whole-page trash or restore |
| `office-hours` | Run an interactive pre-coding session (Personal/External/Refactor track + 4 Scope Modes, premise challenge, 2–3 approaches, and a concise Decision Brief) |
| `personal-memory` | Find relevant, source-linked personal context in an authorized private conversation with the owner |
| `pixel-use` | Operate a paired physical Pixel on an isolated display, verify input and transfers, and release the session |
| `read-sources` | Route searches and reads across sites, job boards, Notion and WeChat, and check availability with `read-sources doctor` |
| `shop-search` | Search JD, Taobao/Tmall, Xianyu, and SMZDM in parallel using Chrome or a supported shopping connector with top-N SKU verification |
| `social-publish` | Prepare verified copy and a Notion review before approval for each channel |
| `telegram-digest` | Export Telegram group/channel transcripts and shared images read-only via `tdl` for cited key-point digests |
| `ui-vault` | Use local design references and clean-room recipes, then verify composition and interactions on desktop and mobile |
| `voice-memo-notion` | Preserve transcript evidence and verify saved recording notes |
| `walkthrough-video` | Render narrated 1080p walkthrough videos with neural TTS, preview checks, and single-layer subtitles |
| `whatsapp` | Manual-only WhatsApp local search, inspection, and guarded send workflow backed by `wacli` (`--read-only` by default) |
| `winlab` | Run trusted tests on a shared Windows desktop, verify returned files and remove the session workspace |
| `x-search` | Search public X posts through a configured SocialData account |

## Inactive reference

[Daily Favorites Processing](automation-skills/daily-favorites-processing/REFERENCE.md) is historical documentation only. It has no automatic trigger. The [Favorites Engine](favorites-engine/README.md) tools remain available for authorized tasks.

<details>
<summary><strong>Manual installation &amp; maintenance notes (for agents or manual setup)</strong></summary>

## Install & Use

- **Install selectively:** Each folder is a self-contained package (`SKILL.md` + optional scripts/assets). Installing a skill does not install external CLIs, sign into accounts, or enable schedules.
- **Shared delivery defaults:** Install `delivery` and point your harness's global rules to it (`AGENTS.md` / equivalent) rather than duplicating rules.
- **Preserve host manifests:** Keep `SKILL.md` frontmatter (including `disable-model-invocation`) and `agents/openai.yaml` when copying packages.
- **Keep private data out of Git:** Store local destinations, Notion IDs, and adapter config in `~/.config/personal-skills/`. See [docs/SETUP.md](docs/SETUP.md) for per-skill dependencies and `settings.json`.

## Maintenance & Verification

```sh
python3 tools/check_release.py
python3 tools/check_release.py --run-tests
```

- Verify installed links with `python3 tools/check_release.py --check-links --links-dir <directory>`. Each selected skill should point to its source in this checkout.
- `--run-tests` discovers and executes all offline unit test suites across the repository (these do not test live authenticated services).

</details>
