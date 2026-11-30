# UX Review Mode

Load this guide whenever `$council` runs in **UX mode** (usability, user flows, onboarding, interaction feel, state transitions, error recovery, or live accessibility).

## Scope & Lineage

UX mode evaluates how an interface works over time under real or simulated user tasks—not static visual taste alone. It synthesizes public UX evaluation standards and agent-audit practices:

- **Foundational heuristics & ergonomics:** Nielsen's 10 Usability Heuristics, Norman's signifiers and conceptual models, Hick's Law, Fitts's Law, and WCAG 2.2 AA accessibility.
- **Task & flow auditing:** Trunk Test (instant orientation), narrated Interaction Flow walkthroughs, Goodwill Reservoir friction tracking, Mindless Choice & Happy-Talk checks, journey dead-end & empty/error-recovery audits, and technical DOM/state/accessibility integrity.

## Evidence Capture Rules

Static screenshots alone are insufficient for UX sign-off. Capture dynamic interaction evidence before dispatching reviewers, and preserve **blindness hygiene** (strip target scores, pass rules, round numbers, attempt suffixes, and polish branch names from all bundle paths, traces, and reviewer briefs). Use purely descriptive section headings in `trace.md` (for example, `Destructive Actions` or `Form Validation`, never `Guard Gap` or `Broken Flow`) so the trace states observed behavior without telegraphing conclusions.

### Mode A — Frozen UX Evidence Bundle (default, all 4 reviewers)

Freeze a neutral temporary evidence directory (for example `/tmp/ux-bundle-<neutral-id>/`) containing:

- `charters.md` — 2–4 goal-based user task charters (cold-start orientation, primary workflow, edge/error recovery, keyboard/theme/locale/responsive pass) with expected user outcomes.
- `trace.md` — chronological, self-contained behavioral log per charter:
  - Step actions, observed response latency/feel, URL/route or view transitions, and accessibility-tree / DOM state diffs.
  - Non-happy-path state checks: empty, loading/slow, validation/API error, permission denial, cancel/undo/Back/Esc behavior, long-content overflow, narrow/compact viewport, and light/dark/locale switches.
  - Goodwill Reservoir meter (`start 70`, tracking concrete friction drains and trust/efficiency fills across steps).
  - Objective UX telemetry: keyboard-only traversal (`Tab` / `Shift+Tab` / `Enter` / `Escape`, focus visibility, focus traps), `axe-core` / semantic ARIA or AX role checks, console/network errors, and Web Vitals (`LCP` / `CLS` / `INP`) where applicable.
- `captures/` — neutral-named PNG screenshots (or screen-recording keyframes) keyed to charter steps and edge states (`01-landing-light.png`, `02-flow-error.png`, etc.).

**Platform capture rules:**
- **Web apps:** Use the configured browser workflow (such as BrowserOS neo or Playwright) against the running app or temporary local preview server. Close task-created browser tabs and tear down temporary servers after capture unless retention is explicitly requested.
- **Native desktop / mobile apps:** Capture headless audit renders or simulator/device snapshots across core journeys (onboarding, primary surface, settings/secondary views, permission/error/empty/overflow states) paired with a strictly factual, source-grounded `trace.md` covering keyboard shortcuts, focus rules, `Reduce Motion` / animation timing, destructive-action guards, recovery paths, and relevant behavioral or state-machine test results.

**Multimodal resilience:** Keep `trace.md` detailed and self-contained so text-only or trace-only reviewers can still evaluate behavioral UX accurately without guessing. Every reviewer must declare **per-surface `Coverage`** with exact capture counts inspected (for example, `web: visual + trace (11/11); native: source-only` or `native: visual + trace (23/50)`).

### Mode B — Blind Cold-Start Playtest (optional, for discoverability & onboarding)

When onboarding friction or first-time discoverability is the core question:

1. Run 1–2 primary reviewers independently against isolated browser contexts or fresh app state **without source code access**, supplying only the entry URL/build and high-level user goals.
2. Require each playtester to record a raw friction log (wrong turns, hesitations, misread labels, retries, dead ends, and screenshots at confusion points).
3. Verify every friction point against source code and runtime behavior in parent verification (Step 4), or feed the friction logs into the full 4-reviewer Council.

## UX Indicators (Score 1–5 Each)

All reviewers score the same 6 indicators using integer `1–5` bands:

| ID | Indicator | What to evaluate |
| --- | --- | --- |
| **I1** | Orientation & Information Architecture | **Trunk Test:** Can a cold user immediately tell what this app/view is, where they are, primary vs. secondary actions, and key navigation without reading filler copy? |
| **I2** | Task Flow Efficiency & Friction | **Mindless Choice & Goodwill:** Is the next step obvious? Are step counts minimal, smart defaults present, and flows free of dead ends, forced detours, or ambiguous buttons? |
| **I3** | Interactive Feedback, Responsiveness & State Transitions | Hover/press/focus/selected states clear and distinct; immediate loading/progress cues; smooth, non-janky transitions with zero layout jump, animation desync, or flicker. |
| **I4** | Edge States, Error Prevention & Recovery | Empty, loading, offline/permission-denied, validation/API error, and long-content overflow states handled; destructive actions guarded; cancel/Back/Esc safe; user input preserved on error. |
| **I5** | Accessibility, Keyboard & Input Ergonomics | Full keyboard-only completion (`Tab`, `Enter`, `Esc`, shortcuts); visible focus rings; zero focus traps; semantic ARIA/AX labels & roles; comfortable hit targets; contrast; `Reduce Motion`, Light/Dark, and narrow/compact layouts. |
| **I6** | Copy Clarity, Localization & Trust | Specific outcome-named labels (no vague "Continue"/"Submit" or happy-talk walls compensating for unclear UI); consistent terminology and locales; honest disclosure of permissions, costs, and side effects. |

### 1–5 Behavioral Anchors

- `1` = **Broken / blocked:** Core task cannot be completed, causes silent failure/data loss, or traps keyboard/focus.
- `2` = **High friction:** Major user confusion, dead end, missing error recovery, or broken state transition.
- `3` = **Usable with noticeable friction:** Task completes, but rough edges, extra steps, or weak feedback erode confidence.
- `4` = **Shippable UX:** Clear, low-friction, recoverable, and accessible; zero verified `P0`/`P1` UX defects.
- `5` = **Reference-grade UX:** Effortless first-run clarity, crisp responsive feel, thoughtful defaults, and graceful recovery.

## UX Defect Severities

Classify UX findings separately from cosmetic visual polish:

- **P0 (Blocker):** Core user task cannot be completed, causes unintended data loss or an unguarded destructive action, exposes a keyboard/focus trap, or fails silently on a valid submit, save, export, or permission action.
- **P1 (Major UX defect):** Dead end, severely misleading label/affordance, silent rejection of invalid/duplicate form input (or error rendered off-screen), missing error recovery or lost input on failure, broken state sync across controls, missing primary keyboard path, or unresponsive/unexplained wait.
- **P2 (Moderate friction):** Extra steps or cognitive hesitation, weak hover/focus/loading feedback, missing empty-state guidance, cramped narrow-viewport layout, or incomplete secondary localization.
- **P3 (Minor UX polish):** Small copy phrasing improvement, subtle micro-interaction timing tweak, or minor spacing/alignment friction with no task impact.

## Required Reviewer Output Format

Instruct every UX reviewer to return:

1. **Scores:** Integer `1–5` for each indicator (`I1`–`I6`), the exact arithmetic mean (`X.XX / 5`), and an **overall integer band (`1–5`)**. Treat the overall band as an independent holistic judgment anchored to the `1–5` definitions—not automatic rounding of the mean—and keep it internally consistent with reported defects: **overall band cannot exceed `3` if any `P1` defect is reported, or `2` if any `P0` defect is reported**.
2. **Coverage:** Per-surface coverage and exact capture count inspected (for example, `web: visual + trace (11/11); native: source-only`), explicitly naming any uninspected artifacts.
3. **Friction / Goodwill Summary:** Top 2–4 friction points or trust-building moments observed across the charters.
4. **Findings (up to 5):** Each with `[P0/P1/P2/P3]`, indicator (`I1`–`I6`), concrete evidence (charter step, capture filename, DOM/a11y cue, or source line), user impact, and a specific proposed fix or verification check.

## UX Pass Gate (Parent Verification Only)

Keep target scores and quorum rules **out of reviewer briefs**. After all reviewers return:

1. **Verify defects first:** Check every claimed `P0`/`P1` defect (and disputed `P2`s) against the live app, trace, or source code. Unverified hallucinations do not block; verified `P0`/`P1` defects always block regardless of reviewer tier.
2. **Compute both pass views transparently:**
   - **Reviewer passing bar (`1–5` scale):** Report each reviewer's exact 6-indicator mean (`mean > 4.0` vs. `mean >= 4.0`) and overall integer band (`>= 4` shippable UX). Explicitly flag any reviewer sitting at exactly `4.00` so strict-above-4 (`mean > 4.0`) and band-4 (`>= 4`) interpretations are unambiguous.
   - **Quorum gate:** Pass requires `0` verified `P0`/`P1` UX defects across all reviewers **AND** either **all 4 of 4** or **at least 3 of 4** reviewers passing the bar. (For partial councils with fewer than 4 available reviewers, require unanimous pass among available reviewers and report partial coverage explicitly.)
3. **Surface dissent & weighting:** Apply `2x` primary / `1x` supporting weights to aggregate summaries and tie-breaks, and always surface a dissenting reviewer's rationale—especially if a Primary (`2x`) reviewer dissents even when quorum passes `3/4`.

## Visual Change Diff Handoff (After Authorized Fixes)

When authorized fixes modify UI layouts or UX flows, make visual before/after verification a standard deliverable to the user:

1. **Preserve matched baselines:** Retain pre-fix (`before/`) captures at the same viewport size, appearance (light/dark), and locale alongside post-fix (`after/`) captures so visual deltas compare apples to apples.
2. **UI comparison plates:** Render two separate `BEFORE` and `AFTER` screenshots side by side and draw high-contrast arrows with numbered circular badges pointing directly to each modified control, label, or spacing fix (`<= 4` arrows per plate; split across unlimited focused plates rather than crowding a single screenshot). Add a compact numbered legend below the panels.
3. **UX flow visuals & live interactive GIFs:** **Never ship `~2s/slide` static montages of disconnected screens as a UX GIF.** Dedicate each UX GIF to **one continuous, coherent end-to-end task** at `12–15 fps` with real visible interaction over time—animated cursor glide, click/tap ripples, typing, real countdown or loading progress, inline error handling, and recovery/completion—ideally recorded as **synced side-by-side Before vs. After loops** executing the identical user task (encoded via Pillow or 2-pass `ffmpeg` `palettegen`/`paletteuse`). For purely static layout, badge, or copy diffs, use static side-by-side Before/After PNG plates instead.
4. **Visual QA before presenting:** Open and visually inspect every generated PNG plate plus representative **start, mid-action (click/typing/countdown/error), and recovery/end** frames of every UX GIF to verify that arrows, cursors, and click ripples align cleanly with real targets and no callouts overlap or clip UI copy. Fix and re-render any misplaced annotation or misaligned cursor before replying.
5. **Blindness boundary:** Never feed Before/After diff plates or fix-labeled captions into blind Council reviewer briefs or bundles; reserve them strictly for presenting verified changes to the user (and reusing them on the related GitHub PR/Issue when authorized).
