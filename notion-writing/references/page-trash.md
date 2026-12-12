# Trash or restore a Notion page

1. Verify the user's explicit request for the exact page and action. Read the owner profile's `references/page-trash.md` if present.
2. Inspect the page ID, exact title, `last_edited_time`, parent, children and `in_trash`. Ask for explicit confirmation before affecting children outside the approved scope. If already in the requested state, report it and stop.
3. Prefer an authorized guarded connector or use [notion_trash.py](../scripts/notion_trash.py) via CLI or MCP. If setup is needed, ask the user to run `python3 scripts/notion_trash.py setup` locally from the skill directory. Never collect credentials in chat.
4. Pass the inspected title and timestamp as `--expected-title` and `--expected-edited-at` (MCP `expected_title` and `expected_edited_at`). Stop and recheck scope if either changed.
5. Read back the same page and its trash state. Reconcile any unknown outcome before retrying. For a workspace-level restore or a confirmed API restore failure, use Notion's Restore UI and verify again. Never permanently delete.
