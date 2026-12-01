---
name: council
description: Suggest Council when independent review could materially change a decision, especially before a costly-to-reverse design choice or a release where failure would be hard to recover from. Run the read-only review only when the user explicitly asks.
disable-model-invocation: true
---

# Council

Adapted from [Theo Browne's Council](https://github.com/t3dotgg/tstack/blob/11e37a74d0a6868c121cd0910ab2b3bd9873b92a/skills/council/SKILL.md) under the [MIT license](LICENSE).

## Reviewers

Use these defaults unless the user specifies a lineup or asks to replace a reviewer:

- Primary (`2×`): Codex with GPT-6.2 Sol (`gpt-6.2-sol`) and Antigravity with Gemini 4 Neon (`gemini-4-neon`, direct model).
- Supporting (`1×`): Command Code via ACP with DeepSeek V4.1 Flash Fast (`deepseek/deepseek-v4.1-flash-fast`) and CodeBuddy Code via ACP with GLM-5.3 Flash (`glm-5.3-flash`).

In T3 Code, resolve the models and provider instances with `orchestrator_capabilities`. Search by model family if an ACP catalog is truncated. Follow the host's delegation rules. Report unavailable reviewers and partial coverage. Ask before substituting a model.

## Run the review

Give every reviewer the same decision question, brief, and evidence. Share only authorized material. Run independent, read-only reviews in parallel when supported.

- **Before building**, share the goal, constraints, and options. Ask for a recommendation, its decisive trade-off, and a quick test of the assumption most likely to change that choice.
- **Before shipping**, share the candidate change, expected behavior, and checks already run. Ask what could still block release and for evidence, user impact, and a suggested fix or check.
- For a usability or user-flow review, read the [UX reference](references/ux-review.md).

Verify the findings. Use observable evidence to judge defects and reviewer weights for subjective calls. Report who reviewed, verified findings, meaningful disagreements, and coverage gaps. Follow project acceptance and delivery rules. Apply fixes or update a PR only when authorized.

## Optional scoring and re-review

Use scores only when requested. Give reviewers the same criteria and scale. Keep targets and prior results out of blind briefs and artifact names. Report each round's scores and rationale, including missing scores. An explicit request such as `Council 9.5` sets a per-reviewer minimum of `9.5/10`. Report verified blockers regardless of score.

One round is the default. After authorized material fixes, use one focused re-review if needed. If the user requests an iterative score target, honor their round limit or use three rounds total. Stop if feedback repeats or further changes would expand scope. Report any unmet target and why.
