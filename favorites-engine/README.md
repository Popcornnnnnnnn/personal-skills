# Favorites Engine Plugin

A self-contained **Antigravity Plugin + Cross-Agent Skill + CLI + stdio MCP Server** that accelerates Daily Favorites Processing by moving deterministic plumbing out of the LLM loop while preserving every audit, readback, and safety invariant.

The [Daily Favorites Processing automation skill](../automation-skills/daily-favorites-processing/SKILL.md) is the workflow entry. This package provides its CLI and MCP operations.

## What Is Inside

| Module | What It Solves |
| --- | --- |
| `engine/sqlite_ledger.py` | Replaces 2+ MB `state.json` full-file rewrites and 16–86 loose JSON files/run with an ACID SQLite WAL ledger, content-addressed SHA-256 blobs, one-call `commit_empty_run`, and a ~2 KB `compile_agent_brief`. |
| `engine/notion_client.py` | Direct pure-stdlib Notion REST client (`2022-06-28`) with incremental `last_edited_time` SQLite dedup cache (~2ms lookup) and automatic GET readback verification. |
| `engine/vision_ocr.py` | Change-gated 4fps `ffmpeg` timeline scanner + on-device macOS Apple Vision Neural Engine (`VNRecognizeTextRequest`) OCR + speech-band audio classifier. |
| `engine/neo_helpers.py` | Versioned, PII-free BrowserOS neo Saved Helpers for parallel XHS, Douyin, and TikTok probing. |
| `engine/fast_gate.py` | Bilibili CLI prober (<1s) + Zero-LLM empty-run gate + Map-Reduce parallel worklist builder. |
| `engine/micro_capture.py` | Awake-time probe + macOS idle check + Raycast Script Command (`integrations/raycast/process-favorites.sh`). |
| `engine/mcp_server.py` | Zero-dependency stdio MCP server exposing all 9 engine tools natively to Antigravity, Codex, and Claude Code. |

## Quick CLI Reference

```bash
favorites-engine import-legacy          # Migrate existing state.json into ledger.sqlite
favorites-engine brief                  # ~2 KB compiled turn-1 agent brief
favorites-engine probe-bili             # <1s authenticated Bilibili CLI probe
favorites-engine neo-script --save-helpers  # Emit BrowserOS neo parallel probe script
favorites-engine notion-sync            # Incremental Notion Reading Inbox cache sync
favorites-engine read-video clip.mp4    # Change-gated 4fps Apple Vision OCR + receipt
favorites-engine micro-probe --notify   # Fast awake-time probe + macOS notification
favorites-engine mcp                    # Start stdio MCP server
```

## Privacy & Configuration

Zero personal accounts, database IDs, or API tokens are stored in this repository. Runtime settings are loaded strictly from local owner files under `~/.config/personal-skills/`, `~/.config/daily-brief-publisher/`, or `~/.config/favorites-engine/config.json`.
