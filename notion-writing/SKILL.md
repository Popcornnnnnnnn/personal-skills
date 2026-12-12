---
name: notion-writing
description: "Use before writing, filing, or organizing in Notion, or when the user explicitly selects a whole page to trash or restore. Verify the target, preserve human content and status, and read back the result."
---

# Notion writing methods

User instructions and established project or team schemas take priority. Verify authorization for the action and destination before any change. Installation grants no write, delete or access permission.

## Before a write

- **Local profile:** If `~/.config/personal-skills/profiles/notion-writing/SKILL.md` exists, read it plus only the `references/*.md` files relevant to the target destination (load all only for cross-destination reorganizations or skill maintenance). Keep bindings local, verify live state, and never invent an account or destination when no profile exists.
- **Tool order:** Prefer an authorized Notion MCP connector (pass `verbose: true` on `get_self` when checking workspace ID). Only when no connector is available for reads, use [scripts/notion_api.py](scripts/notion_api.py) (`get --kind page|database|data-source <target>`, `children <target>`, `query --kind data-source|database <target>`; separate token via `setup`). Never write ad-hoc inline REST scripts or read `scripts/notion_trash.py`'s credential for routine reads/writes; stop and report blockers if no authorized writer exists or `setup_required` is returned. Reserve BrowserOS UI for rendered verification or UI-only layout/view edits.
- **Deduplicate & verify target:** Fetch the actual parent, schema, and existing records (search by meaning + stable source/URL/date/recording ID) to reuse the canonical record instead of creating parallel inboxes or root drafts.

## Writing & filing preferences

- Lead with purpose, conclusion, and key points; keep paragraphs scannable using callouts, bullets, comparison tables, and purposeful graphics. Upload durable visuals as native Notion attachments (avoid brittle hotlinked URLs), visually check readability, and fall back to a plain link if upload fails.
- Default to concise English titles and navigation, and Chinese body prose (keeping code/technical terms in English) unless the user or channel specifies otherwise. Keep local paths, internal IDs, timestamps, and execution receipts out of reader prose. Use `humanize-text` when available for substantial editable Chinese prose. Preserve facts, citations, source originals, handwritten text and human edits.
- **Video notes:** Read the full substantive transcript or audio (plus relevant visuals) before writing; never present a partial transcript or secondary summary as a finished article.
- **Dates & layout:** Store entry dates in the dedicated Date property (not in the title—use subject-only titles) and preserve distinct date meanings (review vs. publication vs. capture). Keep distinct destinations separate (reading, journals, recordings, tasks, business docs). Default newly created List views (and similar views) to native List + **Center peek** (`Open pages in: Center peek`; preserve existing views' peek mode unless asked); hide processing metadata where configured while preserving user sort/filter/view state and never inventing deadlines, completions, or positive-practice labels.

## Required `Agent` attribution

- **Format:** Every new agent-written Notion page must populate a visible rich-text `Agent` property as `<harness>:<model>` (e.g., `antigravity:gemini-4-neon`, `opencode:deepseek-v4.1-flash`). Never substitute a body footer, title suffix, comment, or Notion's `Created by`.
- **Live runtime verification:** Verify current-turn harness and model from live runtime metadata (for Codex, locate the session file via `CODEX_THREAD_ID` under `~/.codex/sessions/` and read only `session_meta.originator` and latest `turn_context.model`). Never guess from defaults/earlier turns; use `Unknown` if unverifiable and disclose it.
- **Schema & contributors:** Confirm `Agent` is supported before creating (reuse or add within authorized scope, keep visible, read back exact value; stop rather than creating an unsigned page). Preserve existing authors on later edits and append substantive contributors without duplicates (formatting/upload-only edits do not claim authorship).

## Required reading tracker

- Every user database requires `Mark as read`, `Times read` and `Last read` visible alongside `Agent` in the page header. Standalone pages are exempt. Load [reading button setup](references/reading-button.md) only to configure or verify the tracker.
- Reading status belongs to the user. Never click the button or populate the count or date. Leave both empty on creation and preserve them during edits and migrations.

## Safe updates & readback

- Apply the smallest targeted edit; move existing IDs rather than recreating pages. Preserve comments, children, attachments, links, and human fields.
- Read back parent, identity, body, media, `Agent`, and untouched `Times read`/`Last read` (plus live view queries when view membership matters). API-only readback is sufficient for routine single-item writes into unchanged databases (disclose API-only); verify rendered UI when creating databases or changing views, layouts, buttons, tables, directory order, reminders, or during migrations/batches. Reconcile unknown outcomes before retrying.

## Trash or restore a whole page

Require explicit authorization for the exact page and action. Organizing or deduplicating grants no trash permission. Follow the [guarded procedure](references/page-trash.md) to check identity and child scope, guard against intervening edits and read back the final state. Never permanently delete.
