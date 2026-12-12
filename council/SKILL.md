---
name: council
description: Suggest Council when independent perspectives could materially help with a problem. Run it only when asked.
disable-model-invocation: true
---

# Council

## Reviewers

Use equal votes across distinct model families (minimum 3 seats, auto-expanding to 4–5+ seats when additional active free/promo/burn-down families are available) with `high` reasoning. Honor any lineup or seat count the user requests.

Keep Codex `gpt-6.3-astra` in Seat 1 by default, with `reasoningEffort=high` and `serviceTier=default`. Codex `gpt-6.2-sol` is an approved subagent at `serviceTier=default` and shares Astra's model family. Eligible Gemini models can serve as independent reviewers in the remaining seats.

When `~/.local/bin/pick-model` is available, run `pick-model council` for the lineup. The default order for remaining seats is approved free/0× models, then approved expiring paid quota, with baseline candidates only to reach the three-seat minimum. Use `--complex` to request the pool's complex-task ordering for architecture or plan discussions and `--count N` to set the maximum seat count. If a promo hits quota/429, mark it with `pick-model cooldown <id> --until tomorrow` and take the next eligible, distinct-family candidate.

Baseline fallback lineup (when `pick-model` is unavailable or no promos are active):

| Seat | Provider | Model ID | T3 Code options |
| --- | --- | --- | --- |
| 1 | Codex | `gpt-6.3-astra` | `reasoningEffort=high`, `serviceTier=default` |
| 2 | Command Code | `deepseek/deepseek-v4.1-flash-fast` | `effort=high` |
| 3 | CodeBuddy Code | `glm-5.3-flash` | `thought_level=high` |

In T3 Code, resolve the lineup with `orchestrator_capabilities` and pass settings in `target.options`. Follow host delegation rules. Report missing coverage and ask before substituting a model or lowering effort.

## Review

1. Adapt the question to the problem. Give everyone the same goal, constraints, and authorized evidence. For usability, use the [UX reference](references/ux-review.md). For design docs, specs, or READMEs, use the [spec review reference](references/spec-review.md).
2. Run independent, read-only reviews in parallel when supported. Ask for conclusions, evidence, and what would change the answer.
3. Verify findings and report who reviewed, key findings, disagreements, and gaps. A verified blocker counts even if only one reviewer finds it. Follow project rules and authorization for changes or PR updates.

## Re-review

One round is the default for advice. For authorized revisions, fix verified issues within scope and request a fresh review after material changes. Finish when blockers are resolved and all voters approve.

Score only when requested. For `Council N`, agreement means every voter reaches `N/10` in the same round. Use the same rubric, keep targets and past results out of blind briefs and filenames, and report voting scores, reasons, and gaps.

Use the requested round limit or three rounds total. Stop sooner if feedback repeats or fixes would expand scope. Report anything unresolved.

## Optional closing joke

After the final round, if all voting reviews are in and sharing them with Antigravity is authorized, give them to `gemini-4-hydrogen` with `thought_level=high` when available.

> Write one concise, dry joke. Pick one concrete oddity in the reviews and give it an unexpected comparison or a bit of wordplay. Put the punchline last. Aim at the work. Skip scores, recap, and preamble. Return only the joke, or `SKIP` if nothing lands on its own.

If the joke is grounded and worth sharing, put `[GEMINI_FLUB]` immediately before the joke on the same line in the final reply. Otherwise omit both. Gemini's joke has no effect on voting or pass criteria.
