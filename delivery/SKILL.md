---
name: delivery
description: Complete Git/GitHub delivery and handoff using proportionate validation, direct push or independent PR review, verified fixes, and post-merge cleanup. Use when delivering changes, handing work between agents, or cleaning up delivered branches and worktrees; ordinary code browsing does not require it.
---

# Delivery rules

## Choose a path

- **Direct push** for bounded, low-risk changes.
- **Pull request** for multi-module, high-risk, or other non-trivial work (one PR per complete goal).

An explicit user choice to push directly or waive review overrides workflow defaults, even on high-risk work—record skipped checks honestly. Repository protections and access restrictions still apply.

## Before either path

- Read the task and project rules. Verify the target repo, branch, and publication scope.
- Check `git status` and check the diff for secrets or private data. In agent-managed repos where the user does not hand-edit files, own your delivery end-to-end (verify, commit, and push completed work so no dirty tree is left behind). If you encounter prior-agent uncommitted changes in an owned repo that are clean, safe, and pass checks, commit and push them rather than asking the user to review or triage diffs; ask only if changes are broken, conflicting, or cross an approval/risk gate. Otherwise preserve unrelated human edits and stage only task files.
- Keep each repo's main checkout a follower of `origin/<default>`: update it only with `git pull --ff-only`, and never leave commits or merges on its default branch unpushed. Deliver from a branch or worktree based on `origin/<default>`, push, then fast-forward the main checkout; uncommitted local edits there are fine. If it has already diverged, reconcile in a separate worktree, push, then fast-forward.
- Reuse an existing GitHub Issue or PR and verify ownership before taking over. Open a new Issue only for substantive bugs, features, or tracked follow-up.

## Direct push

1. Run proportionate checks and review the diff.
2. Commit and push to the authorized branch; verify the remote head and report what was validated.
3. Delete task-created branches, worktrees, and temporary files with no undelivered changes or active use.

## Pull request

1. Validate the candidate and open or update the PR. Follow the repo's title convention with a concise, outcome-focused title (why the change matters, not internal mechanics). Open the body with the user-facing problem and brief fix rather than a file/function inventory, and include a short `Verification` section showing observed proof (`Tests kept: none` is valid when no permanent test cleared the repo's bar). The current session owns review, fixes, re-review, and authorized merge.
2. Run a fresh independent review of the current candidate (one reviewer per round; reviewer must not edit files or spawn subagents). For large, high-impact, or safety-critical changes, prefer a model from a different model family; fall back to another model in the same family only if no usable cross-family model is available.
3. Track findings with stable IDs (`R1`, `R2`, ...) and a brief ledger (`fixed` / `disagree` / `declined` + evidence). Verify every finding against source before editing—never agree just to end the loop:
   - Block on concrete P0/P1 defects (broken intended behavior, safety/security failures, data loss or corruption, contract mismatches).
   - Treat speculative edge cases, style preferences, or bare "add a test" asks that fail the repo's permanent-test bar as non-blocking nits; decline them in one line with evidence and list non-blocking P2/P3 follow-ups in the PR summary.
   - Prefer fixes that delete or narrow code over new flags, caches, or helpers; check `git diff --shortstat` after fixes and trim scope creep before re-reviewing.
   - When a finding is one instance of a wider class (e.g. tests that pass without proving their claim), sweep the scoped diff for the rest and fix them together before re-review. Give the re-reviewer the original findings ledger and the fix diff.
   - Round 1 reviews the full scoped diff; later rounds use a fresh review task checking only open IDs and incremental changes since the prior round. Stop early when only nits remain. Cap fix-and-re-review at two rounds (extend only when requested or for evidenced security, data-loss, or concurrency blockers). If a finding stays disputed after two replies or the round cap ends, present both sides briefly for the user to decide; never treat an incomplete, timed-out, failed, or budget-exhausted review as a pass—report unresolved blockers, the retained branch/PR, and the next step.
4. Recheck the remote head and complete the authorized merge once required checks and review pass.
5. Delete task-created local branches (including squash-merged ones), worktrees, and temporary files with no undelivered changes or active use. Keep anything uncertain and say why.

## Boundaries and releases

- Owned private repos: authorized work may push working branches and open draft/review PRs after a sensitive-content check. Keep separate approval gates for force-pushes, unreviewed merges to protected `main`, out-of-scope public/upstream/company writes, live configs, deployments, and device actions.
- At milestones, pauses, or handoffs, commit verified work and push its tracked working branch.
- Build, sign, or install release candidates only from a clean committed SHA and tag shipped commits; treat dirty-tree builds as scratch tests. Verify install, deploy, and physical acceptance separately from merge.

## Authorship and handoff

Write Issue, PR, and commit text in English, preserving quoted source text. Add one `Agent: <harness>/<model>` line to each agent-written Issue/PR body or comment. Verify the writing agent's harness and active model ID separately from current-turn runtime metadata. Use `Unknown` for each unverified field. Keep host and session details private.

| Verified harness | Signature format |
| --- | --- |
| Codex | `Agent: Codex/<model>` |
| Claude Code | `Agent: Claude Code/<model>` |
| Antigravity | `Agent: Antigravity/<model>` |

T3 Code is a client and orchestrator. Never use a client, launcher, provider name, model family, or reviewer to infer the harness. Ignore `session_meta.originator`, `entrypoint`, and ACP client names for attribution. For Codex, check the current session's latest `turn_context.model` if needed. For Claude Code use the current assistant message's model ID. For Antigravity use the active run's model ID. Preserve historical authorship when editing existing text.

- If blocked on human input, state the blocker, the exact reply or action needed, and what follows, while preserving work. Create watchers, schedules, or cross-chat messages only when explicitly asked.
- When switching harnesses or taking over an existing PR, branch, or thread: record goal, done/remaining work, branch/PR, and new handler so work continues cleanly. Treat the handoff as context, not proof—inspect actual code, current `HEAD`, and uncommitted edits and verify independently. Never defend a flawed implementation just because a prior agent wrote it; simplify or rework when needed. Preserve original Git authorship/co-author credit (model attribution never replaces human contributor credit), and never overwrite or close another contributor's PR or branch without authorization.
