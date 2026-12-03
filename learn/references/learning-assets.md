# Choose the learning outcome

| Outcome | Use when | Proposed result |
| --- | --- | --- |
| **Rule** | A short supported constraint, stable preference, or invariant should guide future sessions | Targeted edit to the appropriate existing project or global rule file; state scope explicitly |
| **Skill** | A reusable multi-step workflow has clear triggers, inputs, outputs, and verification | Targeted update to a matching skill, or a narrowly named new skill |
| **Note / Case** | A useful explanation, tradeoff, or concrete incident/blocker is worth keeping without prescribing behavior | Concise neutral note or traceable case; causes may stay undetermined and no automatic `Good practice` label is added |

## Scoping and reuse rules

- Search existing rules and skills before proposing anything new. State whether the lesson is new, an edge case of an existing asset, or conflicting with one.
- Keep project-specific conventions inside that project's rule file; promote to global rules only when the constraint applies across repositories.
- Respect the active host and repository conventions (for example, a centralized rule-sync repo or skill manager) rather than hardcoding another harness's config paths.
- A single incident may justify a note or case without warranting a global rule or a new skill.
- When proposing a rule or skill change, show the exact text or diff and target file before editing.

Inspired by Google Antigravity's [learn command](https://antigravity.google/docs/commands/learn) (distill, classify, prefer existing assets, propose before writing), extended for cross-harness rule/skill setups plus optional neutral notes and deep reviews.
