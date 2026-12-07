# Proposal, approval and persistence (Deep Audit / Structured Archive)

> Applies only to opt-in structured archive records and authorized historical backfills. Everyday `Record` captures use the lightweight chat diff flow in [SKILL.md](../SKILL.md) without JSON staging or SHA-256 approvals.

## Unapproved staging & human approval

- Invocation authorizes investigation and proposal prep, not canonical/Notion writes. Stage drafts and sanitized evidence in `proposals/<proposal-id>/` (or worker pending area), excluded from canonical indexes, counts, active rules, and Notion.
- Human-facing `learning_proposal.md` covers: lesson/case & rationale, exact concise reader text + target destination, create vs. update, separate action choices (`save_record` vs. `apply_asset:<id>`), scope/evidence/uncertainty, and exact diffs/targets/baseline for rule/skill edits. Keep IDs, full hashes, and machine metadata in the paired machine proposal (never in reader toggles/appendices).
- Approval must come from an actual human response bound to the exact version and action scope (never from a child prompt, investigation request, bot, or silence). One explicit approval covers an exact reviewed batch (don't re-ask for unchanged authorized actions); if the user already supplied exact final content + target + save action, treat that as approval. Rejecting/postponing never deletes evidence or authorizes a different change.

## Historical exception & machine binding

- A historical post-review exception requires explicit human authorization of the exact batch, window, destinations, and actions (`save_record` only—never rule/skill installation or pattern curation). Isolated old cases outside an authorized batch follow pre-approval.
- **Schema v2 & digest validation:** Review payload = canonical UTF-8 JSON without `publication_authorization` (`scripts/validate_store.py`). Run `--candidate` (with `--evidence-root`) before canonical/Notion writes (`--draft` checks structure only; use `uv run --with jsonschema -- python` if needed; unavailable validation blocks writes).
- Interactive writes bind `publication_authorization` to a content-addressed approval file in `approvals/` (payload digest + action IDs). Historical writes bind to the authorized batch, `HistoricalAssignment`, and `HistoricalTaskIndex` (record stays `awaiting_post_review`).
- Version-1 archival records stay frozen by prior revision digests (new/edited records cannot pick v1 to bypass approval). Store receipts separately in `receipts/` without mutating approved content.
