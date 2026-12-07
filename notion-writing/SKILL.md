---
name: notion-writing
description: "Use before writing, filing, or organizing in Notion, or when the user explicitly selects a whole page to trash or restore. Verify the target, preserve human content and status, and read back the result."
---

# Notion writing methods

These are personal working preferences, not universal Notion requirements. A specific user request and an established project/team schema take priority. Publishing or installing this skill grants no permission to save a conversation, execute a task, send a message, schedule work, delete pages or change access.

## Before a write

If `~/.config/personal-skills/profiles/notion-writing/SKILL.md` exists, read that core profile plus only the modular `references/*.md` file(s) relevant to the target destination or operation (load all `references/*.md` only for cross-destination reorganizations or skill maintenance). Keep those bindings strictly local and out of public output, and verify changing facts live—a saved profile does not grant new access or authorize an unrelated action. Without a configured profile, resolve an authorized workspace and destination from the current request and authorized tools; never invent the author's account or destination. A browser workspace switch does not change a connector's identity.

**Tool selection order:** Prefer an authorized Notion MCP connector when available (when verifying workspace ID via a slimmed `get_self` call, request `verbose: true` on the first call). Only when no connector is available for reads, use the optional read-only [helper](scripts/notion_api.py) (`get --kind page|database|data-source <target>`, `children <target>`, `query --kind data-source|database <target>`; separate token via `setup`)—never probe it when an authorized connector is already available. Never write ad-hoc inline REST scripts or read the trash helper's separate credential directly for routine reads or writes (reserve `scripts/notion_trash.py` strictly for its guarded trash/restore workflow below); if no authorized write connector is available or `notion_api.py` returns `setup_required`, stop and report the blocker. Reserve BrowserOS UI for rendered verification or UI-only layout/view edits.

Fetch the actual parent, schema and existing record. Search by meaning plus stable source, canonical URL, date or recording identity. Reuse the correct record; avoid parallel inboxes, category copies and workspace-root drafts. An inaccessible target is a reported blocker, not a reason to select another account or sandbox.

## Writing preferences

- Put the reader's purpose, conclusion and necessary background first. Preserve evidence, meaningful examples, source links and material uncertainty.
- Prefer concise English navigation, titles and generated document prose, except where the user or an established channel has another explicit language rule. Preserve human text and source originals.
- Write documents intended for human reading (reports, analyses, guides, and long-form explanations, not agent-only notes or repo code docs) directly in Notion rather than leaving them as local-only agent files. Break up long unbroken paragraphs by leading with key points, using callouts, concise bullets, and comparison tables, and adding purposeful illustrative graphics (diagrams, visual schematics, or sourced charts). Upload durable visuals as authorized native Notion attachments rather than hotlinked external image URLs that can break with 403/referrer blocks, visually verify attachment render and readability, and fall back to a plain source link if upload fails.
- Use prose, lists, tables and diagrams when they help the reader. Keep nonessential timestamps, local paths, internal IDs, execution receipts and model-processing details in separate operational records. Include original material when requested.
- One source usually becomes one complete article. Keep its original source accessible. Saving is not proof the human has read, liked or accepted it.
- For video reading notes, obtain and read the full substantive transcript or audio before writing the article; check relevant visuals when needed. A secondary summary or partial transcript is not enough. If full coverage is unavailable, report the blocker and retain the source; do not create or present a partial note as the finished article. Preserve any existing record and human content.
- Use stable icons to identify page purpose, without decorating every heading. Keep directory pages brief and avoid empty structure.
- For substantial editable prose, apply an installed humanizer when available while preserving factual qualifications and the writer's voice.

## Required agent attribution

- **Format & property type:** Every new agent-written Notion page must carry a visible rich-text `Agent` property containing `<harness>:<model>` (for example `antigravity:gemini-4-neon` or `opencode:deepseek-v4.1-flash`) so runtime model names do not require new select options. This is required authorship metadata—never substitute a body footer, title suffix, comment, hidden execution receipt, or Notion's built-in `Created by` field.
- **Verify live runtime identity:** Before writing, verify the authoring harness and model from the current session and current turn's runtime metadata (for Codex, when available, use `CODEX_THREAD_ID` to locate its session record under `~/.codex/sessions/` and read only `session_meta.originator` and the latest current-turn `turn_context.model`; other harnesses use their documented runtime metadata). Never copy examples, infer identity from defaults or earlier turns, substitute the uploading integration, or expose credentials, private host details, or session contents. Write `Unknown` for any component that remains unverifiable and disclose the uncertainty.
- **Confirm schema & read back:** Verify that the authorized destination supports `Agent` before creating the page; in a database, reuse a compatible `Agent` property or add the rich-text property within authorized schema scope, keep it visible even when general metadata-hiding defaults apply, populate it at creation, and read back the exact value with the saved page. If the destination cannot store it, stop the dependent save and explain that a compatible authorized destination is needed—do not create an unsigned page, substitute a footer, or move pages or create a new database without authorization.
- **Preserve & append contributors:** Preserve existing author attribution on later edits. When a different agent contributes substantive writing, keep the original value and append the verified contributor as a distinct `<harness>:<model>` entry without duplicates. Formatting-only edits or uploads do not claim authorship, and this rule does not authorize bulk backfilling historical pages or guessing authors.

## Required reading tracker

- **Standard properties on every user database:** Every user database (and every newly created user database) must carry three visible, human-controlled reading-tracker properties:
  - `Mark as read` (`button`): Clicking it only after a careful manual read increments `Times read` by `+1` (via `let(count, This page.Times read, if(empty(count), 1, count + 1))`) and stamps `Last read` with Notion's `Time triggered` token; never click it automatically or trigger it on open.
  - `Times read` (`number`, plain number format; description: *"Add one after a careful read of this page."*): Count of careful manual reads.
  - `Last read` (`date`; description: *"Date/time this page was last carefully read."*): Timestamp or date of the latest careful manual read.
- **Strictly manual & human-owned:** Leave `Times read` and `Last read` empty on new pages, preserve all existing values on edits/migrations, and **never** click `Mark as read`, increment `Times read`, or fill/overwrite `Last read` automatically when opening, saving, or processing a page.
- **Visibility & standalone-page boundary:** Keep `Mark as read`, `Times read`, and `Last read` visible (`Always show`) in each database's shared page header layout (overriding general metadata-hiding defaults alongside `Agent`), while keeping outer list/table views uncluttered unless requested. Standalone pages outside a database (such as native child-page directories) cannot hold custom Notion properties and remain exempt—do not substitute body footers or ad-hoc text counters unless explicitly requested.
- **UI wiring on new databases:** Notion's REST API can create `Times read` and `Last read`, but creating the `Mark as read` button property, wiring its click actions (`Times read` `+1` and `Last read` = `Time triggered`), and setting page-header visibility require Notion UI configuration and rendered UI verification.

## Filing and views

File by purpose in an existing suitable location. A project's established destination takes priority over a personal inbox. Reading, journals, recordings, tasks and business documents can have distinct destinations; do not merge them just to simplify navigation.

For reading libraries, the author's default is a native List with Side peek, a complete article behind each title and only useful human properties visible. Hide processing metadata and Summary where the selected database's rules call for it. Preserve fields and values when changing presentation. Operational trackers retain their established layouts.

For database entries, store the entry's date in the appropriate date property, not in the title. Use a subject-only title and show the date property alongside it when the date helps readers browse. Use the property for date sorting, calendar views and duplicate checks. Preserve the date's meaning; a review date, publication date and capture date are not interchangeable. Native child-page directories retain their separately established naming conventions.

Preserve date meanings and user-selected sort/filter/view state. Do not invent a deadline, reminder, completion or owner. Task progress, evidence, severity, reading disposition and human judgment are separate concepts. A positive practice label requires a specific human nomination where the learning workflow uses that distinction.

## Safe updates and acceptance

Use the smallest targeted update. Preserve comments, children, attachments, links, human edits and schema unless the task authorizes changes. Move existing IDs rather than recreate pages during an authorized reorganization. Keep unique material when resolving duplicates; a redirect can preserve links, and deletion remains a separate authorization.

After writing, fetch the affected record and check its actual parent, identity, body, children/media, required `Agent` attribution and human fields (confirming `Times read` and `Last read` stay untouched), plus relevant live view queries when view membership matters. For routine single-item captures or page text updates into an existing database whose schema, views and shared layout are unchanged, API readback and live view queries are sufficient without opening a browser UI, provided you disclose that verification was API-only. Verify the rendered UI when creating a database or changing views, shared layouts, button properties, table wrapping or native directory ordering, when checking reminder settings, during batch or migration runs, or when explicitly requested. Reconcile unknown outcomes before retrying and stop once acceptance passes. Installing this skill or configuring a writer does not prove an already-running agent has loaded it.

## Trash or restore a whole page

1. Confirm the user explicitly authorized trash or restore for the selected page. Organizing or deduplicating a collection does not authorize trashing pages. Read the owner profile’s `references/page-trash.md` when present.
2. Inspect the page’s exact ID, title, last edited time, parent, children, and trash state. If the action would affect children outside the approved scope, explain the impact and confirm before acting.
3. Use a guarded Notion trash or restore tool with the exact title and edit timestamp. If either guard fails, inspect again and resolve the change before retrying. Read back the resulting state. If the outcome is unclear, inspect before retrying. Use Notion’s own restore UI if the API cannot restore the page. Never permanently delete pages.

Prefer a configured guarded connector. The optional [helper](scripts/notion_trash.py) exposes the same workflow via CLI and MCP. Run `python3 scripts/notion_trash.py --help` from this skill directory. If authorized setup is needed, ask the user to run `python3 scripts/notion_trash.py setup` in their own terminal. It prompts privately and uses a separate credential from the hosted Notion connector.

## Maintain the method

Keep reusable methods here. Update private destinations, ongoing grants and account configuration in the local owner profile, after the corresponding user instruction. Preserve current constraints when separating these layers; do not convert historical receipts into new authority or claim other writers were synchronized without evidence.
