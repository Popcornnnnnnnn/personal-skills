# Spec and document review

Use this reference for design docs, specs, RFCs, or public READMEs.

## Step 0: Cold-read paraphrase (before the panel)

Run one fresh, read-only reviewer before the full panel to surface hidden assumptions and missing contracts.

- **Reviewer choice:** Use `pick-model role reviewer --executor-family <draft-family>` with the same data scope. Exclude the drafting family and the nonvoting lead from all review routes, including the `command-code` baseline. Report missing coverage if no eligible reviewer remains.
- **Strict isolation:** Pass only the target document. Omit prior conversation history and forbid reading repository source code or sibling files.
- **Required output:**
  1. A 3–5 sentence plain-language paraphrase of the document's goal, core contract or invariants, boundaries, and key trade-offs.
  2. Self-containment blockers only: undefined terms, internal contradictions, missing edge-case branches, or gaps where an implementer would have to guess. Do not propose redesigns here.
- **Pass-through gate:** Pause and ask the user to clarify the document only when the paraphrase contradicts an explicit requirement agreed in the current conversation, or when the cold reader finds a verified self-containment blocker that would invalidate the panel review. Otherwise proceed directly to Step 1 and place the cold-read paraphrase at the top of the final report so the user can spot any unstated intent drift at a glance.

## Step 1: Grounded panel review

Run the Council lineup in parallel with the same document plus authorized codebase paths, constraints, and evidence.

- Focus the panel on architectural trade-offs, conflicts with existing code, edge cases, and simplification rather than re-litigating wording already checked in Step 0.
- Give every voter identical evidence so equal voting and `Council N` scoring remain directly comparable.
- On re-review, skip Step 0 unless the core contract or document structure changed materially.

## Optional: Drift check

Run only when the user asks to check whether existing docs, specs, or READMEs still match the codebase. Skip Step 0.

- Give every reviewer the target document(s) and the relevant source paths.
- Report only verified mismatches between documented claims and live code (outdated docs, unimplemented promises, or undocumented behavior changes), citing exact paths and recommending whether to update the doc or the code. Skip style nits and redesign pitches.
