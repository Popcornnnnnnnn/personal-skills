---
name: notion-writing
description: "Use before writing, filing, or organizing in Notion, or when the user explicitly selects a whole page to trash or restore. Verify the target, preserve human content and status, and read back the result."
---

# Notion writing methods

These are personal working preferences, not universal Notion requirements. A specific user request and an established project/team schema take priority. Publishing or installing this skill grants no permission to save a conversation, execute a task, send a message, schedule work, delete pages or change access.

## Before a write

Read the configured owner profile when present: read the core profile `SKILL.md` plus only the modular `references/*.md` file(s) relevant to the target destination or operation (load all `references/*.md` only for cross-destination reorganizations or skill maintenance). It contains the actual workspace, destinations, per-channel language rules and existing local constraints. Keep those bindings out of public output. If there is no profile, resolve an authorized workspace and destination from the current task before writing. A browser workspace switch does not change a connector's identity.

Fetch the actual parent, schema and existing record. Search by meaning plus stable source, canonical URL, date or recording identity. Reuse the correct record; avoid parallel inboxes, category copies and workspace-root drafts. An inaccessible target is a reported blocker, not a reason to select another account or sandbox.

## Writing preferences

- Put the reader's purpose, conclusion and necessary background first. Preserve evidence, meaningful examples, source links and material uncertainty.
- Prefer concise English navigation, titles and generated document prose, except where the user or an established channel has another explicit language rule. Preserve human text and source originals.
- Write documents intended for human reading (reports, analyses, guides, and long-form explanations, not agent-only notes or repo code docs) directly in Notion rather than leaving them as local-only agent files. Break up long unbroken paragraphs by leading with key points, using callouts, concise bullets, and comparison tables, and adding purposeful illustrative graphics (diagrams, visual schematics, or sourced charts uploaded into Notion and visually checked for readability).
- Use prose, lists, tables and diagrams when they help the reader. Keep nonessential timestamps, local paths, internal IDs, execution receipts and model-processing details in separate operational records. Include original material when requested.
- One source usually becomes one complete article. Keep its original source accessible. Saving is not proof the human has read, liked or accepted it.
- For video reading notes, obtain and read the full substantive transcript or audio before writing the article; check relevant visuals when needed. A secondary summary or partial transcript is not enough. If full coverage is unavailable, report the blocker and retain the source; do not create or present a partial note as the finished article. Preserve any existing record and human content.
- Use stable icons to identify page purpose, without decorating every heading. Keep directory pages brief and avoid empty structure.
- For substantial editable prose, apply an installed humanizer when available while preserving factual qualifications and the writer's voice.

## Required agent attribution

Every new agent-written Notion page must have an `Agent` property containing `<harness>:<model>`, for example `codex:gpt-6-astra` or `opencode:deepseek-v4.1-flash`. Use a rich-text property so runtime model names do not require new select options. This is required authorship information, not a body footer, title suffix, comment or hidden execution receipt. Notion's built-in Created by value identifies the account or integration and is not a substitute.

Before writing, verify the authoring harness and model from the current session and current turn's runtime metadata. For Codex, when available, use `CODEX_THREAD_ID` to locate its session record under `~/.codex/sessions/` and read only `session_meta.originator` and the latest current-turn `turn_context.model`. Other agents use their documented runtime metadata. Use the verified public-facing harness name and model identifier; do not copy these examples, infer identity from a default or earlier turn, or substitute the uploading integration for the author. If a component remains unverifiable after checking available metadata, write `Unknown` for that component and disclose the uncertainty. Never expose credentials, private host details or session contents.

Confirm that the authorized destination supports the property before creating the page. In a database, reuse a compatible `Agent` property or add the rich-text property within the authorized schema scope; keep it visible in the page's properties even when general metadata-hiding defaults apply. Populate it as part of creation, and read back the exact value with the saved page. If the destination cannot store it, stop the dependent save and explain that a compatible authorized destination is needed. Do not create an unsigned page, substitute a footer, or move pages or create a new database without the necessary authorization.

Preserve existing author attribution during later edits. If a different agent contributes substantive writing, retain the original value and add the verified contributor as a distinct `<harness>:<model>` entry in the same property, without duplicates. A formatting-only edit or upload does not claim authorship. This rule applies to future new pages; it does not authorize bulk backfilling historical pages or guessing their authors.

## Filing and views

File by purpose in an existing suitable location. A project's established destination takes priority over a personal inbox. Reading, journals, recordings, tasks and business documents can have distinct destinations; do not merge them just to simplify navigation.

For reading libraries, the author's default is a native List with Side peek, a complete article behind each title and only useful human properties visible. Hide processing metadata and Summary where the selected database's rules call for it. Preserve fields and values when changing presentation. Operational trackers retain their established layouts.

For database entries, store the entry's date in the appropriate date property, not in the title. Use a subject-only title and show the date property alongside it when the date helps readers browse. Use the property for date sorting, calendar views and duplicate checks. Preserve the date's meaning; a review date, publication date and capture date are not interchangeable. Native child-page directories retain their separately established naming conventions.

Preserve date meanings and user-selected sort/filter/view state. Do not invent a deadline, reminder, completion or owner. Task progress, evidence, severity, reading disposition and human judgment are separate concepts. A positive practice label requires a specific human nomination where the learning workflow uses that distinction.

## Safe updates and acceptance

Use the smallest targeted update. Preserve comments, children, attachments, links, human edits and schema unless the task authorizes changes. Move existing IDs rather than recreate pages during an authorized reorganization. Keep unique material when resolving duplicates; a redirect can preserve links, and deletion remains a separate authorization.

After writing, fetch the affected record and check its actual parent, identity, body, children/media, required `Agent` attribution and human fields, plus relevant live view queries when view membership matters. For routine single-item captures or page text updates into an existing database whose schema, views and shared layout are unchanged, API readback and live view queries are sufficient without opening a browser UI, provided you disclose that verification was API-only. Verify the rendered UI when creating a database or changing views, shared layouts, table wrapping or native directory ordering, when checking reminder settings, during batch or migration runs, or when explicitly requested. Reconcile unknown outcomes before retrying and stop once acceptance passes. Installing this skill or configuring a writer does not prove an already-running agent has loaded it.

## Trash or restore a whole page

1. Confirm the user explicitly authorized trash or restore for the selected page. Organizing or deduplicating a collection does not authorize trashing pages. Read the owner profile’s `references/page-trash.md` when present.
2. Inspect the page’s exact ID, title, last edited time, parent, children, and trash state. If the action would affect children outside the approved scope, explain the impact and confirm before acting.
3. Use a guarded Notion trash or restore tool with the exact title and edit timestamp. If either guard fails, inspect again and resolve the change before retrying. Read back the resulting state. If the outcome is unclear, inspect before retrying. Use Notion’s own restore UI if the API cannot restore the page. Never permanently delete pages.

Prefer a configured guarded connector. The optional [helper](scripts/notion_trash.py) exposes the same workflow via CLI and MCP. Run `python3 scripts/notion_trash.py --help` from this skill directory. If authorized setup is needed, ask the user to run `python3 scripts/notion_trash.py setup` in their own terminal. It prompts privately and uses a separate credential from the hosted Notion connector.

## Maintain the method

Keep reusable methods here. Update private destinations, ongoing grants and account configuration in the local owner profile, after the corresponding user instruction. Preserve current constraints when separating these layers; do not convert historical receipts into new authority or claim other writers were synchronized without evidence.

## Local owner context

If `~/.config/personal-skills/profiles/notion-writing/SKILL.md` exists, read that core profile plus only the task-relevant `references/*.md` file(s) for this task's private destinations, environment and established constraints. Keep that profile local. Verify changing facts live; a saved profile does not grant new access or authorize an unrelated action. Without a configured profile, resolve the required inputs from the current request and authorized tools; never invent the author's account or destination.
