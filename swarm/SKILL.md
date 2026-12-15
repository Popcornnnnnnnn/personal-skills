---
name: swarm
description: Coordinate a team of subagents for a bounded task in T3 Code or another host with delegation. Use for explicit Swarm requests or authorized multi-agent work that benefits from parallel ownership, independent falsification, competing solutions, or staged handoffs. Skip routine solo work and discussions about agent design.
---

# Swarm

Keep one lead responsible for the user's outcome. Use the host's existing delegation, permissions and progress UI. A mode selects how workers cooperate. It grants no additional access, spending, publishing or automation authority.

## Choose the split

Honor an explicit mode. Otherwise identify the main uncertainty and pick the smallest useful team. Keep tightly coupled edits with one writer. If there is no useful split, work directly unless the user requires separate workers. For a planning request, describe the split without dispatching.

- **Parallel** — Divide independent deliverables by output or file ownership. Agree on shared interfaces first. Let the lead own shared files and integration. For example, split an import feature into the parser and an independent fixture suite against the same contract.
- **Adversarial** — State a falsifiable claim and what would overturn it. Give an independent worker raw evidence, the claim and the relevant constraints. Ask for the smallest counterexample or a discriminating test. Reproduce challenges and distinguish an unrefuted claim from a verified one. Preserve any separately requested Council or formal review procedure.
- **Tournament** — Freeze the baseline, allowed changes, correctness checks, comparable budgets and tie-breaker before starting alternatives. Keep candidates blind to one another. Reject invalid or untested entries. Run the same checks on each eligible result, select at most one and keep the baseline if none improve it. With no reliable comparison, report the uncertainty.
- **Pipeline** — Name each prerequisite and its acceptance check. Start downstream work only after verifying the matching input revision or artifact. On failure return the specific gap to its owner. Invalidate dependent results when inputs change. Parallelize independent stages where useful.

## Dispatch

Use the host's model routing and privacy rules before assigning work. In T3 Code use provider-native subagents for ordinary same-provider work when supported. Use `delegate_task` for a different provider, explicit settings, background work or an isolated worktree. Check `orchestrator_capabilities` before the first T3 delegation as the host directs. Follow the returned `next` for completion and cancellation. Keep this work under the original thread. No new top-level chats, recurring tasks or Workflow runs are needed.

For execution, dispatch the ready assignments and keep the lead working on independent checks. Give each worker a self-contained brief with only the inputs it needs.

> Deliver [one result] against [baseline and inputs]. You own [scope]. Stay within [read/write limits and budget]. Check [acceptance criterion]. Return the artifact or finding, revision, reproducible evidence and unresolved gaps to the lead. Do not delegate further or take external actions.

Use separate host-managed worktrees for concurrent code edits. Confirm each worker sees the required baseline, especially for local or uncommitted changes. If isolation is unavailable, serialize writes and parallelize read-only work. Keep independent review on the exact candidate. Never silently replace an unavailable requested model or simulate a separate worker.

## Finish

Track outstanding owners, dependencies and results in the current run. Reconcile partial changes before retrying failed work. Stop redundant workers through their original host. If a worker stalls, narrow the remaining question or report the blocker instead of repeating an unchanged attempt.

Verify returned evidence against the actual artifacts. Integrate only authorized changes and rerun the acceptance checks on the combined result. Preserve existing review and approval gates. Reply once with the outcome, decisive evidence, material disagreement and any unverified part. If native delegation is unavailable, disclose the limitation and continue only the parts achievable within scope.
