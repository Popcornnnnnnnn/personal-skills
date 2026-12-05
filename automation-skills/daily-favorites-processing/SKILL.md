---
name: daily-favorites-processing
description: "Guide the authorized Daily Favorites Processing automation through scoped inventory, verified archive, and separately authorized cleanup."
---

# Daily Favorites Processing

Load this entry from the Daily Favorites Processing automation prompt. Use the account and folder scope in that prompt and the private `~/.config/personal-skills/profiles/saved-content-review/SKILL.md`. The automation prompt controls its mode and timing.

1. Use `favorites-engine brief` and the existing `saved-content-review/scripts/state.py due` gate before scanning. For the focused parallel inventory, use the engine's Bilibili probe and generated BrowserOS neo script for the enabled sources.
2. Finish an empty run only after independent before and after inventory checks meet the verified-empty contract. Keep unknown or inaccessible sources visible in the status.
3. Follow the [saved-content workflow](../../saved-content-review/WORKFLOW.md) for nonempty runs, including full source coverage, canonical source deduplication, independent save readback, cleanup authorization, and recovery. Follow [Notion Writing](../../notion-writing/SKILL.md) when filing, keeping one complete source-faithful article per source and preserving human judgments, notes, tags, dates, and reading status. TikTok Favorites are archive-only under the scheduled workflow.
4. Verify the final lists and ledger before reporting. Keep source cleanup distinct from archival and preserve unverified or unfinished items for recovery.

See [Favorites Engine](../../favorites-engine/README.md) for the existing CLI and MCP operations.
