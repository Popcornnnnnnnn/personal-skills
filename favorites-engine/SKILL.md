---
name: favorites-engine
description: "High-speed deterministic engine for Daily Favorites Processing: SQLite WAL ledger, Zero-LLM empty fast-gate, BrowserOS neo Saved Helpers, change-gated 4fps Apple Vision OCR, and direct Notion REST Reading Inbox publishing."
---

# Favorites Engine

Use this skill (and the bundled `favorites-engine` CLI / MCP server) to run Daily Favorites Processing 5–15x faster while preserving every verification, readback, and safety invariant of `saved-content-review`.

## Fast Workflow

1. **Turn 1 compiled brief** (replaces reading 10+ skill files):
   - MCP: `favorites_brief`
   - CLI: `favorites-engine brief`
2. **Parallel deterministic probe**:
   - Bilibili (CLI, <1s): `favorites_probe_bilibili` / `favorites-engine probe-bili`
   - XHS + Douyin + TikTok (BrowserOS neo Saved Helpers, ~8–12s): get the ready-to-run script from `favorites_neo_probe_script` (`save_helpers: true` on first run) and execute it in `browseros-neo.run`.
3. **Fast-gate decision & Map-Reduce worklist**:
   - Call `favorites_plan_worklist` with the `before` (and `after` reload) observations.
   - If `decision == "fast_empty_commit"`, call `favorites_commit_empty` — writes verified SQLite WAL records, `empty-PLATFORM.json`, SHA-256 hashes, `report.md`, and audit in one atomic call.
   - If `decision == "dispatch_workers"`, fan out isolated parallel workers over `new_work_items` (skipping `reconcile_tiktok_archives` and `already_in_notion` automatically).
4. **Change-gated 4fps video reading (Apple Vision Neural Engine)**:
   - Call `favorites_read_video` (`favorites-engine read-video <file.mp4> --source-key <key> --evidence-out <ev.json> --receipt-out <rcpt.json>`).
   - Evaluates every `0.25s` frame (`sample_times` strictly compliant with `reading.md`), runs macOS `VNRecognizeTextRequest` only on changed keyframes, and analyzes audio speech-band energy.
5. **Direct Notion REST dedup & verified publishing**:
   - Sync cache incrementally (~300ms): `favorites_notion_sync_cache` / `favorites-engine notion-sync`.
   - Instant local dedup lookup (~2ms): `favorites-engine notion-lookup --source-key <key>`.
   - Publish Markdown + automatic GET readback: `favorites_notion_publish` / `favorites-engine notion-publish ...`.
6. **Awake-time micro-capture**:
   - Run `favorites-engine micro-probe --notify` manually or via the bundled Raycast script (`integrations/raycast/process-favorites.sh`).

## Safety Boundaries

- Reads private account IDs, Notion database IDs, and API tokens strictly from local owner configuration (`~/.config/personal-skills/`, `~/.config/daily-brief-publisher/`, or `~/.config/favorites-engine/config.json`).
- Never populates human-owned Reading Inbox columns (`Tags`, `My Notes`, `Next`, `Reading Status`, `Topic`, `Read On`).
- Keeps `state.json` interoperability via `favorites-engine import-legacy` and `favorites-engine export-legacy`.
