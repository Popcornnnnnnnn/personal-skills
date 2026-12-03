# Favorites Engine Plugin Rules

When running Daily Favorites Processing or manual favorites capture:

1. **Start with `favorites_brief`** (or `favorites-engine brief`) on turn 1 instead of manually reading 60 KB of reference markdown or grepping `state.py`.
2. **Use `favorites_probe_bilibili` + `favorites_neo_probe_script`** instead of rewriting BrowserOS neo scraping JS from scratch.
3. **Take the fast empty path**: when `favorites_plan_worklist` returns `decision: "fast_empty_commit"`, finish atomically with `favorites_commit_empty` rather than crafting 16 manual JSON files.
4. **Use `favorites_read_video`** for caption/mixed videos: it samples every `0.25s` to satisfy `reading.md` while running on-device Apple Vision OCR only on changed keyframes.
5. **Publish via `favorites_notion_publish`** (direct Notion REST API + automatic GET readback) and deduplicate via `favorites_notion_sync_cache` to avoid MCP serialization failures and cloud-skill 404 deadlocks.
6. **Preserve every safety invariant**: never delete or unfavorite an item before verified archive readback + ready gate; keep TikTok archive-only on scheduled runs; never touch human-owned Notion fields (`Tags`, `My Notes`, `Next`, `Reading Status`, `Topic`, `Read On`).
