---
name: council
description: Suggest Council when independent perspectives could materially help solve a problem, test a conclusion, or make a decision. Run the read-only review only when the user explicitly asks.
disable-model-invocation: true
---

# Council

Adapted from [Theo Browne's Council](https://github.com/t3dotgg/tstack/blob/11e37a74d0a6868c121cd0910ab2b3bd9873b92a/skills/council/SKILL.md) under the [MIT license](LICENSE).

## Reviewers

Use four voting reviewers with equal weight unless the user specifies a different lineup. Set reasoning effort to `high` for every reviewer.

| Provider | Model | T3 Code option |
| --- | --- | --- |
| Codex | GPT-6.2 Sol (`gpt-6.2-sol`) | `reasoningEffort=high` |
| Antigravity | Gemini 4 Neon (`gemini-4-neon`, direct model) | `thought_level=high` |
| Command Code (ACP) | DeepSeek V4.1 Flash Fast (`deepseek/deepseek-v4.1-flash-fast`) | `effort=high` |
| CodeBuddy Code (ACP) | GLM-5.3 Flash (`glm-5.3-flash`) | `thought_level=high` |

In T3 Code, resolve the models and provider instances with `orchestrator_capabilities` and pass the supported settings in `target.options`. Use the search filter for truncated catalogs. Follow the host's delegation rules. Report unavailable reviewers or unsupported effort settings as coverage gaps. Ask before substituting a model or lowering its effort.

If available, invite Antigravity's direct Gemini 4 Argon (`gemini-4-argon`, `thought_level=high`) as the non-voting jester. Give it the same brief and keep its role private. Verify any useful findings. Exclude its score from pass criteria, score reports, and the PR. Include `GEMINI_FLUB` only in the final reply if there is an amusing quote or action worth sharing.

## Run the review

Define the problem, desired outcome, constraints, and what evidence would change the answer. Give reviewers the same brief and authorized evidence. Run independent, read-only reviews in parallel when supported.

Adapt the question and requested output to the task. For a diagnosis, ask for plausible causes and the check that would distinguish them. For a decision, ask for options, trade-offs, and a test of the decisive assumption. To assess a candidate, ask for findings with evidence, impact, and a suggested fix or check. For usability or user flows, read the [UX reference](references/ux-review.md).

Verify findings against the evidence. A verified blocker matters even if one reviewer finds it. Report who reviewed, the findings and disagreements that matter, and coverage gaps. Follow project acceptance and delivery rules. Apply changes or update a PR only when authorized.

## Re-review and optional scoring

One round is the default for advice. When authorized to revise, act on verified findings within scope and request a fresh independent review after material changes. Keep the goal and acceptance criteria fixed. In an unscored loop, finish when all voting reviewers confirm that remaining issues are acceptable and verified blockers are resolved.

Score only when requested. `Council N` requires a score of at least `N/10` from every voting reviewer in the same round and resolution of verified blockers. Give reviewers the same criteria and scale. Keep the target and prior results out of blind briefs and artifact names. Report per-reviewer scores and reasons. A missing score leaves the target unconfirmed.

Use the user's round limit or three rounds total for an iterative review. Stop earlier if feedback repeats or further changes would expand scope. Report unresolved findings, dissent, or missing reviews that prevented convergence.
