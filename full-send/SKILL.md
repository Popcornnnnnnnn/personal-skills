---
name: full-send
description: Deliver a requested change end to end with direct proof, independent review, and push or merge. Use when the user says "full send", or when delivering a change and their standing rules make full send the default.
---

# Full Send

Under `full send`, the user hands off the task end-to-end and is not actively watching intermediate updates. Own the work from its current state through verified delivery (direct push or merged PR, following the repo's delivery rules) without stopping for routine check-ins.

It applies when either holds:

- The user says `full send` for the current task.
- The user's standing rules (such as a global `AGENTS.md`) make it the default, and the task asks for a change.

Without either, do not assume it. Questions, research, and plans are not requests for a change, and a narrower instruction for the current task wins, such as "show me the diff first" or "don't merge".

## Scope of authorization

`full send` grants permission to:

- Run the direct local verification methods that Proof requires (test suites, linters, typechecks, dev servers, app launches, configured browser/simulator checks, and screenshots) without pausing for routine ask-first testing prompts.
- Rebase the task's own branch onto the latest default branch and push with `--force-with-lease`.
- Complete delivery once the gate passes: direct push for bounded, low-risk changes in an owned repository, or merge the task's PR using the repository's normal merge method.

Still preserve all hard safety and repository boundaries:

- Follow repository test commands, fixtures, and permanent CI test bars.
- Never bypass branch protection (`--admin` or equivalent), force-push shared/default branches, or merge when required checks or human change-requests are unresolved.
- Never cross unapproved external or destructive gates: production deployments, live DNS/firewall/cloud config changes, data deletion, payments, identity/account changes, public/upstream/company writes outside explicit task scope, closing another contributor's PR, or host/OS security approval prompts.

## Workflow

Follow [delivery/SKILL.md](../delivery/SKILL.md) for path choice, independent review (IDs/ledger, round cap, diff hygiene), PR/push execution, and post-merge cleanup. Under `full send`, stay active from step 1 through step 6, never end a turn while waiting on CI or review bots without an active watcher, and never post "still waiting" filler.

1. **Implement minimally.** Complete the requested goal with the smallest clean change that solves the real problem; avoid scope creep and branch when taking the PR path or when the default branch is protected.
2. **Prove it directly.** Collect first-hand evidence observed in this session for every change in the diff (see **Proof**). If you cannot prove the change, stop and ask.
3. **Run independent review.** For PRs or non-trivial/high-risk changes, execute the fresh cross-family independent review loop in [delivery/SKILL.md](../delivery/SKILL.md#pull-request) (2–3 rounds max; stop early when only nits remain). If an item stays disputed after two replies or the round cap ends without approval, stop and ask the user with 2–3 lines per side.
4. **Deliver and watch.**
   - **Direct push path** (bounded, low-risk owned repo without branch protection): follow [delivery/SKILL.md](../delivery/SKILL.md#direct-push).
   - **PR path:** rebase onto freshly fetched default branch, open/update the PR per [delivery/SKILL.md](../delivery/SKILL.md#pull-request), and monitor CI/review bots:
     - In T3 Code, handle existing failures/comments first, then call `watch_pull_request` and end your turn (owning thread only; delegated children never watch). When woken, act only on checks/comments newer than the latest push; otherwise end quietly.
     - Outside T3 Code, use the host's supported PR-wait mechanism rather than tight polling loops.
5. **Pass the delivery gate and finish.** Confirm every item in **Delivery gate** on the latest commit. For PRs, `git fetch` right before merging; if BEHIND, DIRTY, or overlapping new base commits exist, rebase, `--force-with-lease`, and wait for green again. Merge through normal branch protection and finish cleanup per [delivery/SKILL.md](../delivery/SKILL.md#pull-request).
6. **Report concisely.** Report the commit SHA or PR/merge link, direct Proof observed (including permanent tests added or `Tests kept: none`), review outcome, and every non-trivial judgment call made on the user's behalf.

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
