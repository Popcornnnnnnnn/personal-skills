---
name: full-send
description: Trigger ONLY when the user explicitly says "full send" to authorize end-to-end autonomous implementation, direct proof, independent review, and delivery/merge.
---

# Full Send

When the user explicitly invokes `full send`, they are handing off the task end-to-end and are not actively watching intermediate updates. Own the work from its current state through verified delivery (direct push or merged PR, following the repo's delivery rules) without stopping for routine check-ins.

Never assume `full send` autonomy unless the user explicitly requested it in the current task.

## Scope of authorization

An explicit `full send` request grants permission to:

- Run the direct local verification methods that Proof requires (test suites, linters, typechecks, dev servers, app launches, configured browser/simulator checks, and screenshots) without pausing for routine ask-first testing prompts.
- Rebase the task's own branch onto the latest default branch and push with `--force-with-lease`.
- Complete delivery once the gate passes: direct push for bounded, low-risk changes in an owned repository, or merge the task's PR using the repository's normal merge method.

Still preserve all hard safety and repository boundaries:

- Follow repository test commands, fixtures, and permanent CI test bars.
- Never bypass branch protection (`--admin` or equivalent), force-push shared/default branches, or merge when required checks or human change-requests are unresolved.
- Never cross unapproved external or destructive gates: production deployments, live DNS/firewall/cloud config changes, data deletion, payments, identity/account changes, public/upstream/company writes outside explicit task scope, closing another contributor's PR, or host/OS security approval prompts.

## Workflow

Stay active from step 1 through step 6. Do not end a turn while waiting on CI or review bots without an active watcher, and never post "still waiting" filler.

1. **Implement minimally.** Complete the requested goal with the smallest clean change that solves the real problem. Avoid speculative refactors or scope creep. Create a dedicated branch when taking the PR path or when the default branch is protected.
2. **Prove it directly.** Collect first-hand evidence observed in this session for every change in the diff (see **Proof**). If you cannot prove the change, stop and ask.
3. **Run independent review (PR or non-trivial changes).** Before opening or merging a PR—and for any multi-module, high-risk, or safety-critical change—run a fresh independent review (one reviewer per round, read-only, no subagents), preferring a different model family when available. Track findings with stable IDs (`R1`, `R2`, ...) and a ledger (`fixed` / `disagree` / `declined` + evidence). Cap fix-and-re-review at 2–3 rounds (Round 1 full; later rounds use a fresh review task checking only open IDs and incremental changes since the prior round; stop early when only nits remain). Verify every finding against source before editing—never agree just to end the loop. Prefer fixes that delete or narrow code, check `git diff --shortstat` to catch diff bloat, prove each fix, and decline speculative or low-signal test asks in one line with evidence. If an item stays disputed after two replies or the budget ends without approval, stop and ask the user with 2–3 lines per side.
4. **Deliver and watch.**
   - **Direct push path** (bounded, low-risk changes in an owned repo without branch protection): verify `git status` and diff for secrets or private data, re-run affected checks, commit and push to the authorized branch, verify the remote head, and clean up temporary artifacts.
   - **PR path** (multi-module, high-risk, protected branch, or repo requiring PRs): rebase onto freshly fetched default branch, open or update a concise problem-focused PR with a brief Verification section (`Tests kept: none` when only ephemeral proof was used), and monitor CI and review bots.
     - In T3 Code, handle existing failures/comments first, then call `watch_pull_request` and end your turn (only the thread owning the PR watches; delegated children never watch). When woken, act only on checks/comments newer than the latest push; if nothing needs action, end the turn quietly.
     - Outside T3 Code, use the host's supported PR-wait mechanism rather than tight polling loops.
5. **Pass the delivery gate and finish.** Confirm all gate conditions on the latest commit (see **Delivery gate**). For PRs, run `git fetch` right before merging; if the branch is BEHIND, DIRTY, or touched by new base commits on overlapping files, rebase, push with `--force-with-lease`, and wait for green again. Merge through configured branch protection, then clean up task-created local branches, worktrees, and temporary files.
6. **Report concisely.** In the final message, report: the commit SHA or PR link (and merge commit if merged), direct Proof observed (including permanent tests added or `Tests kept: none`), review outcome, and every non-trivial judgment call made on the user's behalf.

## Proof

Proof is evidence you observed yourself in this session—not assumptions or mocked-only passes:

- Reproduce the original failure first when feasible, apply the fix, and verify the same reproduction passes.
- Run the repository's real verification commands (typecheck, lint, unit/integration tests, release checks).
- Ephemeral tests or scripts that fail before and pass after are valid proof; delete them before committing unless they meet the repo's bar for permanent CI tests.
- For UI or runtime behavior, launch and inspect the actual rendered or running result rather than relying solely on unit mocks. Keep live production deploys separate unless explicitly authorized.

## Delivery gate

Do not push/merge under `full send` until every item holds on the latest head:

- Direct Proof covers every behavioral change in the diff, and no secrets or private data appear in staged changes.
- Required local checks and CI checks are green on the latest commit.
- Independent review and automated review bots have finished; every verified P0/P1 blocker is fixed and re-verified, and dismissed findings have a written reason.
- No human review still requests changes.
- For PRs, the branch is current with the default branch and GitHub reports it mergeable.

## Asking the user

Because the user is not watching routine messages, a plain chat question can go unnoticed. Before interrupting the user:

1. Call `unwatch_pull_request` if watching a PR in T3 Code so the thread returns to the user's inbox.
2. Use the harness's structured question tool when available (`ask_question`, `AskUserQuestion`, `request_user_input`, etc.) so the thread visibly waits for input.
3. Include enough context to decide without rereading the thread: PR/commit link, exact blocker, concrete options, and your recommendation first.

Ask only when you genuinely cannot continue alone:

- You cannot obtain direct Proof for the change.
- The delivery gate cannot pass and you cannot fix the blocker within scope.
- The next step crosses a hard safety or approval boundary.
- The goal is materially ambiguous in a way that changes the outcome.
- Another commit or PR makes this work obsolete.

If no question tool is available or no answer returns, take the safe path: leave the PR open and unmerged (or hold the risky push) and lead the final message with the exact question.
