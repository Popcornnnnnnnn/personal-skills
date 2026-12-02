---
name: delivery
description: Complete Git/GitHub delivery and handoff using proportionate validation, direct delivery or independent PR review, verified fixes and authorized completion. Use when delivering changes, handing work between agents, or cleaning up delivered branches and worktrees; ordinary code browsing does not require it.
---

# Delivery rules

## Choose a path

- **Direct push** for bounded, low-risk changes.
- **Pull request** for other changes, including multi-module or high-risk work. Use one PR per complete goal.

Follow an explicit user choice to push directly or waive review, even for a high-risk change. Record skipped checks. Repository protections and access restrictions still apply.

## Before either path

- Read the task and project rules. Verify the destination repository, branch, and publication scope. Check for sensitive content and preserve unrelated changes.
- Reuse the existing GitHub Issue or PR and check its ownership before taking over. Create Issues for substantive bugs, features, or work that needs tracking.
- Keep fast unit tests under 2 seconds per package for routine edits. Put multi-second training, dataset generation, and model-export smoke tests behind an explicit slow-test flag and run them once before the final push. For independent modules, agree on interfaces early, work concurrently in separate worktrees, and run one combined integration check and PR review at the end.

## Direct push

1. Run the relevant checks and verify the diff.
2. Commit and push to the authorized branch. Verify the remote head and report what was validated.

## Pull request

1. Validate the candidate and open or update the PR. The current session owns review, fixes, re-review, and authorized merge.
2. Review the current candidate in a fresh reviewer session or through an independent review process. For large, high-impact, or safety-critical changes, prefer another provider or model when available. For Codex, default to `6.2-sol`, with `gpt-6.1-terra` as the fallback. Exclude `gpt-oss-120b`.
3. Verify findings for correctness, scope, and impact. Block on concrete P0/P1 defects such as safety or security failures, data loss or causal leakage, broken runtime behavior, and contract mismatches. Fix verified blockers and cap fix-and-re-review at two rounds. Record P2/P3 observations in the PR summary. Report an incomplete or failed review as pending or failed, with any unresolved blockers, the retained branch or PR, and the next step.
4. Recheck the remote head. Complete the authorized merge once required checks and review pass.

## Permissions and checkpoints

- Authorized work on an owned private repository can include pushing working branches and opening draft or review PRs after a sensitive-content check. Repository access, publication, deployment, and device permissions come from the task and project. Keep the separate gates for force-pushes, merges to protected `main` without required review, public/upstream/company writes outside scope, live configuration, deployments, and device actions.
- At milestones, handoffs, and pauses, commit verified work and push its working branch. Keep unfinished work on its own tracked branch.
- Build, sign, or install release candidates from a clean committed SHA. Tag installed or shipped versions on their commits. Treat dirty-tree builds as scratch tests. Verify installation, deployment, and physical acceptance separately from a merge.
- For personal skill changes on the author's Mac, update `personal-skills` in the same pass. Keep private IDs, URLs, and paths under `~/.config/personal-skills/profiles/<skill>/`. Keep `~/.cc-switch/skills/<skill>` linked to the repo package and remove retired packages and broken links. Run `python3 tools/check_release.py`, offline tests, and a privacy check, then commit and push.

## GitHub authorship

Write Issue, PR, and commit text in English and preserve quoted source text. Add one `Agent: <harness>/<runtime-reported-model>` line to each agent-written Issue or PR body or comment.

Verify both fields from current-session and current-turn runtime metadata before posting. With Codex, when `CODEX_THREAD_ID` is available, use it to find the session under `~/.codex/sessions/` and read only `session_meta.originator` and the latest current-turn `turn_context.model`. For other harnesses, use equivalent session or runtime metadata. Use configuration only if it identifies the actual model used. Use `Unknown` for any part still unverified. Keep private host details and session contents out of public text. Include a concise original session reference for substantial PRs when available.

## Handoff and cleanup

- If blocked on human input, name the blocker, the specific reply or action needed, and what follows. Preserve the work. Resume a finished agent through an explicit handoff. Create watchers, schedules, or cross-chat messages only on explicit request.
- When switching harnesses, leave the goal, completed work, remaining work, and branch or PR in the same task. Preserve authorship and record the new handler so work continues from one implementation.
- After verifying delivery, remove only task-created branches, worktrees, and temporary files with no undelivered changes, needed evidence, or active use. Keep uncertain items and explain why. Preserve required CI and ordinary repository maintenance.
