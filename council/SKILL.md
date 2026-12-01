---
name: council
description: Suggest Council when independent perspectives could materially help with a problem. Run it only when asked.
disable-model-invocation: true
---

# Council

## Reviewers

Use four equal votes and `high` reasoning. Honor any lineup the user requests.

| Provider | Model ID | T3 Code option |
| --- | --- | --- |
| Codex | `gpt-6.2-sol` | `reasoningEffort=high` |
| Antigravity | `gemini-4-neon` | `thought_level=high` |
| Command Code | `deepseek/deepseek-v4.1-flash-fast` | `effort=high` |
| CodeBuddy Code | `glm-5.3-flash` | `thought_level=high` |

In T3 Code, resolve the lineup with `orchestrator_capabilities` and pass settings in `target.options`. Follow host delegation rules. Report missing coverage and ask before substituting a model or lowering effort.

If available, add Antigravity's `gemini-4-hydrogen` with `thought_level=high` as the non-voting jester. Give it the same brief and keep its role private. Use only voting scores in results and pass criteria. Share an amusing moment under `GEMINI_FLUB` in the final reply if it merits mention.

## Review

1. Adapt the question to the problem. Give everyone the same goal, constraints, and authorized evidence. For usability, use the [UX reference](references/ux-review.md).
2. Run independent, read-only reviews in parallel when supported. Ask for conclusions, evidence, and what would change the answer.
3. Verify findings and report who reviewed, key findings, disagreements, and gaps. A verified blocker counts even if only one reviewer finds it. Follow project rules and authorization for changes or PR updates.

## Re-review

One round is the default for advice. For authorized revisions, fix verified issues within scope and request a fresh review after material changes. Finish when blockers are resolved and all voters approve.

Score only when requested. For `Council N`, agreement means every voter reaches `N/10` in the same round. Use the same rubric, keep targets and past results out of blind briefs and filenames, and report voting scores, reasons, and gaps.

Use the requested round limit or three rounds total. Stop sooner if feedback repeats or fixes would expand scope. Report anything unresolved.
