# Read the actual information carrier

Used inside `saved-content-review` without adding tools, permissions, background jobs, or paid spend.

## 1. Classify, then read

- **`text`:** Complete source text + relevant images (`text_complete:true`).
- **`speech`:** Complete audio + relevant visual checks (ASR success != accuracy).
- **`captions`:** Full on-screen text + key visuals; confirm audio is `music_only` or `none` (never run ASR on music-only soundtracks). Extract densely (baseline 4 fps / `<= 0.25s` gap covering start through end), OCR + visually review every caption/change group, and retain private evidence.
- **`mixed`:** Satisfy both `speech` and `captions`.
- **Unknown carrier:** Retain source and report what needs inspection (nonzero waveform or garbled ASR never proves narration vs. captions).

## 2. Full-reading receipt (`reading_receipt`)

Required on new knowledge `archived`/`complete` records (`record` sets `reading_contract_required`; `ready` revalidates before cleanup). Record `source_key`, `carrier`, `audio_kind`, `basis`, and `evidence_path` while pending before calling `plan` (`plan` permits ASR only for `speech`/`mixed`).

```json
{
  "version": 1, "source_key": "douyin:123", "carrier": "captions", "audio_kind": "music_only",
  "basis": "explicit human confirmation; actual frames inspected", "evidence_path": "private-existing-observation.json",
  "duration_seconds": 2, "visuals_verified": true,
  "captions": {"sample_times": [0, 0.25, 0.5, 0.75, 1, 1.25, 1.5, 1.75, 2], "all_text_reviewed": true, "changes_reviewed": true, "unresolved_low_confidence": 0, "unreadable_intervals": []}
}
```

For `speech`/`mixed`, set `audio_kind: "speech"` and include `speech`: `method` (`"asr"` or `"listening"`), `recognition_verified: true`, full-duration `reviewed_ranges` (including checked non-speech), `language`, `expected_language`, `segments`, and `suspicious_segments: []`. Wrong language, suspicious segments, or repeated long phrases block ASR acceptance.

## 3. Gap-aware cleanup acceptance (opt-in)

When the user explicitly authorizes cleanup after all accessible material is processed and residual gaps are disclosed in the saved note, record `cleanup_acceptance: "available_content_with_disclosed_gaps"` and `gap_acceptance_receipt` (keeping `coverage_complete: false`). Required JSON fields (`version: 1`, `criterion`, `source_key`, `source_url`, `note_url`, plus hashed `{path, sha256}` references to unchanged files):
- **`authorization`:** `kind: "explicit_user_available_content_cleanup"`, `source_key`, `criterion`, nonempty user `request_text`.
- **`accessible_review`:** `source_key`, `all_accessible_processed: true`, `unprocessed_accessible: []`, nonempty `processed_material`, hashed `evidence`.
- **`note_readback`:** `source_key`, `source_url`, `note_url`, `page_id`, verified `save_intent_id`, `source_verified: true`, `content_verified: true`, timezone-aware `observed_at`, full saved `body`, hashed `evidence`.
- **`residual_gaps`:** Nonempty list of `{id, description, reason, note_text (exact substring in saved body), evidence}`.

Keep fully-read counts separate from gap-accepted cleanup counts; never skip processable material or delete unknown records.

## 4. Bounded recognition & intent reconciliation

- **Resume planning:** Run `state.py plan --key KEY --file REQUEST` with current human `authorization` and `resume_reason` (`manual_request` | `user_clarification` | `source_changed` | `tool_changed`).
- **Attempt cap (`<= 2` total across runs):** Reconcile prior receipts first via `reading_attempt_history_evidence` (`source_key`, `history_complete: true`, full `prior_attempts`; sealed as immutable `reading_prior_attempts`—missing history != 0). Include `next_attempt` (`engine`, `model`, `source_revision`, `estimated_cost`) in `plan` and append to `reading_attempts` via `record` before running. Only 1 initial attempt + 1 alternative (requires different model or verified source revision + concrete `difference_evidence`; never reset history). Default `reading_cost_limit: 0`; positive spend requires `reading_cost_currency` + `reading_cost_authorization`. Never start a 3rd job without a new explicit decision.
- **Mutation intents & unknown outcomes:** Before saving or cleaning up, record `save_outcome: "pending"` + unique `save_intent_id` (or `cleanup_outcome: "pending"` + `cleanup_intent_id`). Uncertain responses become `unknown` and block `plan`/`ready` until cleared via an incoming `reconciliation_evidence` JSON (`source_key`, `stage` `save`|`cleanup`, current `intent_id`, confirmed `outcome` `verified`|`not_applied`, and independent readback `evidence_path`). Execute authorized cleanup once, then reload and verify state.
