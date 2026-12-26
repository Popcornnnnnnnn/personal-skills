---
name: council
description: Run independent reviews with a user-chosen panel only when the user explicitly requests Council.
disable-model-invocation: true
---

# Council

Announce that you are using the Council Skill. Use the models the user named for this review. If the lineup is incomplete, ask in one question for the missing details. For example, “How many reviewers would you like, and which models should take part?” If the user already gave a count, ask only for the names.

Check that each requested model is available and authorized for the material and cost. Ask before replacing an unavailable model. Keep the agreed lineup throughout the review.

Give each reviewer the same question, constraints and authorized evidence. Run independent, read-only reviews in parallel where supported. For usability, see [UX review](references/ux-review.md). For documents or implementation drift, see [spec review](references/spec-review.md).

Verify findings and summarize who participated, where reviewers agreed or disagreed, the supporting evidence and any gaps. Highlight a verified blocker even if only one reviewer found it. Score only on request, using a shared rubric.
