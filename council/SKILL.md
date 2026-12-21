---
name: council
description: Suggest Council when independent perspectives could materially help with a problem. Run it only when asked.
disable-model-invocation: true
---

# Council

## Reviewers

Use equal votes across distinct model families (minimum 3 seats, auto-expanding to 4–5+ seats when additional active free/promo/burn-down families are available) with `high` reasoning. Honor requested lineups and seat counts within the eligibility rules below.

Resolve roles with `pick-model role <name>`. For private or company data, including `boonray/`, `Mail` and `Finance`, pass `--scope private` to every selection command regardless of the working directory. The default `council-lead` coordinates and synthesizes without voting. Exclude its model across providers from all seats, independent reviews and fallback. Use only eligible `subagent` routes and the registry's required provider settings.

Seat an eligible Gemini first. Follow `council-first` order, allowing Pi Ultra only for authorized public or nonconfidential personal work. Keep all private and company material out of Pi Ultra. If no preferred route qualifies, try another eligible Gemini, then the next eligible family.

Run `pick-model council` for distinct families, with `--complex` for complex tasks and `--count N` for the maximum seat count. Check availability, sharing authorization and lead exclusion for every seat. After Seat 1, use approved free/0× models first, then approved expiring paid quota, with baseline candidates only to reach three seats. On quota/429, skip the failed route, delegate cooldown recording to `Models`, and take the next eligible distinct family. Use only approved paid and API-billed channels.

If the CLI is unavailable, consult `~/Workspace/agent-rules/routing/registry.json` for `council-first` and `council-baseline` in order. Independently verify eligibility and availability, skip unverifiable routes and report unfilled seats.

In T3 Code, resolve the lineup with `orchestrator_capabilities` and pass settings in `target.options`. Follow host delegation rules. Report missing coverage and ask before substituting outside the approved lineup or lowering effort.

## Review

1. Adapt the question to the problem. Give everyone the same goal, constraints, and authorized evidence. For usability, use the [UX reference](references/ux-review.md). For design docs, specs, or READMEs, use the [spec review reference](references/spec-review.md).
2. Run independent, read-only reviews in parallel when supported. Ask for conclusions, evidence, and what would change the answer.
3. Verify findings and report who reviewed, key findings, disagreements, and gaps. A verified blocker counts even if only one reviewer finds it. Follow project rules and authorization for changes or PR updates.

## Re-review

One round is the default for advice. For authorized revisions, fix verified issues within scope and request a fresh review after material changes. Finish when blockers are resolved and all voters approve.

Score only when requested. For `Council N`, agreement means every voter reaches `N/10` in the same round. Use the same rubric, keep targets and past results out of blind briefs and filenames, and report voting scores, reasons, and gaps.

Use the requested round limit or three rounds total. Stop sooner if feedback repeats or fixes would expand scope. Report anything unresolved.

## Optional closing joke

After the final round, if all voting reviews are in and sharing them with Antigravity is authorized, use `pick-model role council-joke` if available.

> Write one concise, dry joke. Pick one concrete oddity in the reviews and give it an unexpected comparison or a bit of wordplay. Put the punchline last. Aim at the work. Skip scores, recap, and preamble. Return only the joke, or `SKIP` if nothing lands on its own.

If the joke is grounded and worth sharing, put `[GEMINI_FLUB]` immediately before the joke on the same line in the final reply. Otherwise omit both. Gemini's joke has no effect on voting or pass criteria.
