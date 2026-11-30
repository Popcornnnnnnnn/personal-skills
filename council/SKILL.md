---
name: council
description: Run an explicit, read-only dual-mode Council review (Standard: code, UI, or decisions; UX: user flows, onboarding, interaction feel, and usability) with weighted primary (Codex, Gemini Neon) and supporting (DeepSeek V4.1 Flash Fast, GLM-5.3 Flash) reviewers. Use only when the user asks to run Council.
disable-model-invocation: true
---

# Council

Adapted from [Theo Browne's Council](https://github.com/t3dotgg/tstack/blob/11e37a74d0a6868c121cd0910ab2b3bd9873b92a/skills/council/SKILL.md), under the [MIT license](LICENSE).

## Reviewers

Use four independent reviewers by default across two weight tiers:

- Primary (`2x` weight): Codex with GPT-6.2 Sol (`gpt-6.2-sol`).
- Primary (`2x` weight): Antigravity with Gemini 4 Neon (`gemini-4-neon`). Select the direct Neon model.
- Supporting (`1x` weight): Command Code via ACP with DeepSeek V4.1 Flash Fast (`deepseek/deepseek-v4.1-flash-fast`).
- Supporting (`1x` weight): CodeBuddy Code via ACP with GLM-5.3 Flash (`glm-5.3-flash`).

Use any reviewer the user explicitly requests in place of the corresponding default. In T3 Code, resolve the requested models and provider instances with `orchestrator_capabilities` (pass `search`, such as `"deepseek"` or `"glm"`, when a large ACP catalog is truncated), reuse an applicable capability result, and delegate according to the host's orchestration rules. In other hosts, use an available delegation tool that can run each requested model independently. Do not let an unavailable supporting reviewer block the Council; report unavailable reviewers and any partial coverage. Honor explicit model choices and ask before substituting a model.

## Modes

- **Standard mode (default):** Review code diffs, static UI/screenshots, or architecture and product decisions.
- **UX mode:** Activated when the user asks to review UX, usability, onboarding, interaction feel, or user flows. Read [references/ux-review.md](references/ux-review.md) before starting, capture and freeze a neutral **UX Evidence Bundle** (`charters.md`, `trace.md`, and `captures/*.png`—or run isolated Cold-Start Playtesters without source code), and evaluate all 6 UX indicators (`I1`–`I6`) on a `1–5` scale. Static screenshots alone cannot verify UX.

## Review

1. Freeze the review scope and give each reviewer the same brief and candidate. Use the same diff, decision criteria, before/after screenshots, or UX Evidence Bundle (`charters.md`, `trace.md`, `captures/`) for all reviewers. Include the intended behavior, relevant constraints, and verification already run. Share only authorized material.
2. Preserve blindness whenever unbiased evaluation or scoring matters: keep target scores, passing thresholds, quorum rules, round numbers, attempt suffixes (such as `-r2` or `-v3`), prior-round framing, and polish-pass branch names out of both the brief and artifact paths (use neutral paths for exported screenshots, traces, or snapshots).
3. Start the reviews in parallel when supported. Keep them read-only and independent. In Standard mode, ask each for up to three findings with impact, evidence, and a proposed fix or check (or for a decision, a recommendation and its decisive trade-off). In UX mode, require the 6-indicator output template (`I1`–`I6` integers, exact mean, independent overall band `1–5` capped at `≤ 3` on `P1` and `≤ 2` on `P0`, per-surface `Coverage` with capture counts, friction log, and up to 5 findings) from [references/ux-review.md](references/ux-review.md).
4. Verify the findings against the candidate and relevant checks. Judge concrete defects on verified evidence regardless of tier; apply the `2x` primary / `1x` supporting weights to judgment calls, tie-breaks, and aggregate scores. Report agreement, meaningful disagreements, and missing coverage. The parent agent owns any fixes the user authorized, and whenever those fixes touch UI or UX, produces **Visual Change Diffs** for the user handoff (see below). Carry forward the project's existing acceptance and delivery rules.

## Visual Change Diffs (UI & UX Handoff)

Whenever Council findings lead to UI or UX changes, clearly show the user **what changed visually** in the handoff rather than relying on a text summary alone. Do not cram everything into one image—use as many focused pictures as needed (aim for `<= 4` numbered arrows per plate):

- **UI changes:** Provide **two separate Before and After screenshots** (framed side by side or paired) with crisp numbered arrows pointing directly to every changed region and a short numbered legend. Use static Before/After PNG plates (not GIFs) for purely static layout or copy diffs.
- **UX changes:** A UX GIF **must show real user interaction over time—never a slideshow of unrelated static UI differences**. Dedicate **one coherent end-to-end user task per GIF** (create multiple focused GIFs instead of splicing disconnected screens together). Record smooth interactive motion (`12–15 fps`) with visible user intent (animated cursor glide, click/tap ripple, typing, real countdown/loading ticks, inline validation → correction → completion/recovery). Prefer **synced side-by-side Before vs. After UX GIFs** running the same user task so the friction delta is felt immediately.
- **Visual QA & blindness:** Inspect every annotated PNG plate plus start, mid-action, and recovery/end frames of every GIF before replying to confirm accurate arrow/cursor placement and legibility. Keep Before/After diff plates and UX GIFs strictly for the user handoff (and optional authorized PR/Issue reuse); never pass before/after fix framing into blind Council reviewer briefs or bundles. See [references/ux-review.md](references/ux-review.md) for the capture and annotation workflow.

## Scoring & Convergence

Apply these guardrails when scores or multi-round iterations (such as `/goal` loops) are requested:

- **Rubric scale:** Give all reviewers the same rubric. Prefer integer `1–5` bands with explicit behavioral anchors (for example, `4 = shippable with no visible defects`, `5 = reference-grade`) over `0.1`-precision `10`-point scales unless the user mandates another scale.
- **Pass gates (Standard mode):** Gate on zero verified `P0`/`P1` defects across all reviewers plus the `2x`/`1x` weighted aggregate (or primary-pair consensus) on subjective dimensions. Avoid unweighted headcount votes or raw per-model `min`-cell cutoffs across models with different baseline strictness; if a user-specified unweighted gate stalls on inter-model calibration drift, surface the drift and ask before looping further.
- **Pass gates (UX mode):** Gate on zero verified `P0`/`P1` UX defects across all reviewers **and** a reviewer quorum where **4 of 4** or at least **3 of 4** reviewers pass the `1–5` bar (report both strict `mean > 4.0` across `I1`–`I6` and overall `≥ 4 / 5` band transparently, flagging any `4.00` tie; partial councils with `< 4` reviewers require unanimous pass). Always surface dissenting rationale, especially from a Primary (`2x`) reviewer.
- **Stop condition:** Run at most one fresh review round after material fixes by default. In explicit multi-round runs, cap iterations at `2–3` rounds on unchanged inputs and criteria, or stop once a round finds zero new verified `P0`/`P1` defects and the weighted aggregate plateaus (within `0.2` on a `10`-point scale, or unchanged band on `1–5`). Prefer expanding audited artifacts or criteria (for example, accessibility, localization, keyboard flows, or contrast checks) over re-scoring the same captures.

Report the actual reviewers, rounds, verified findings, and remaining blockers. Label any missing review or score explicitly. Only write to a PR when the user or delivery workflow has authorized the write.
