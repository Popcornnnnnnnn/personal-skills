---
name: learn
description: "Capture lessons from recent work into rules, skills, or concise notes with a fast diff-first flow by default and an optional deep evidence-backed review mode."
---

# Learn

Use only when the human explicitly invokes this skill. A correction, praise, or task completion alone is not an invocation or write approval.

## Default: Fast Capture (`Record`)

Use this lightweight flow unless the user explicitly asks for a deep audit or structured archive:

1. **Isolate the lesson:** Review only the current task's visible context (or the user's explicit focus). Separate verified facts from assumptions or unknowns. If nothing reusable emerged, say so and stop.
2. **Classify the outcome:** Pick the smallest useful asset using [learning-assets.md](references/learning-assets.md) — a **Rule** (short constraint or preference), a **Skill** (reusable multi-step procedure), or a **Note / Case** (neutral knowledge or unresolved incident). Do not force a rule or skill for a one-off event, and never turn a project detail into a global rule.
3. **Prefer updates over new files:** Inspect relevant existing rules, skills, or notes first and propose a targeted edit rather than creating duplicates.
4. **Propose before writing:** Show one concise proposal directly in chat:
   - the lesson and scope (project vs. global);
   - the exact target file or destination;
   - the exact diff or concise reader text.
   If proposing both a saved note and a rule/skill edit, present them as separate choices. Never use heavy JSON staging, SHA-256 approval files, or local archive validators for everyday `Record` captures.
5. **Apply and verify on explicit approval:** Once the user approves, apply only the approved edits, run the target repo's required sync or validation step (if any), and verify the written result.

## Opt-in: Deep Audit (`Review`)

Use only when the user explicitly requests a multi-session investigation, chronological backfill, or structured local evidence archive:

- Read [review.md](references/review.md) for task reconstruction, provenance, and counterevidence standards.
- Read [approval.md](references/approval.md) and [storage.md](references/storage.md) only when persisting into a structured local archive or running a separately authorized historical batch.
- Keep `Good practice` ratings strictly reserved for direct, specific human nomination.
- Use an independently scoped reviewer when delegation is authorized and adds confidence; a reviewer cannot approve or publish writes.

## Local owner context

If `~/.config/personal-skills/profiles/learn/SKILL.md` exists, read it once to resolve the owner's real rule/skill repositories, sync commands, and optional note or archive destinations. Keep that profile local and never copy private IDs or paths into public repositories. Without a configured profile, resolve destinations from the active workspace and harness conventions; never invent an account or destination.
