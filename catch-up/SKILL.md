---
name: catch-up
description: Trigger when the user says "catch up" or "catch me up" on an older or idle thread to recover the goal, verify live state, rename the thread, drop and settle obsolete work, or modernize and summarize remaining work in 15 seconds.
---

# Catch Up

Bring the user back into flow on an older or idle thread with minimal cognitive load—or cleanly close and settle it if live evidence shows the work is no longer needed.

Assume the user remembers nothing. Recover the original problem, why it mattered, and the latest agreed goal from the user's messages, including later changes of direction. Read earlier messages if needed. Treat the old title as a clue only. Verify current facts before drawing conclusions.

## Scope of authorization

A `catch up` request authorizes:

- Renaming this thread even if the user previously named it manually.
- Closing this thread's own open PRs and obsolete issues with a one-line reason (following the repo's or global GitHub comment/authorship rules).
- Posting a short handoff note on an overlapping teammate PR when closing ours in favor of theirs (never merge or close another contributor's PR or issue).
- Rebasing a clean task branch onto the freshly fetched default branch and pushing with `--force-with-lease`.
- Stopping task-started processes and resources (dev servers, watchers, tunnels, temp branches/worktrees) strictly by recorded handle (task ID, PID after verifying its command line, or exact branch/resource name)—never by port, broad process name, or wildcard.
- Calling `unwatch_pull_request` and `t3_thread_organize` (`settle`) in T3 Code on a clean **DROP**.

Preserve user work at all times: never discard, reset, or delete uncommitted edits, dirty worktrees, unmerged local work whose value is uncertain, or shared data.

## 1. Check live reality and decide DROP vs CONTINUE

- **Code / Git threads:** Fetch latest `origin` (when a remote exists), inspect default-branch commits since divergence, check `git status` and worktree dirtiness, and inspect live GitHub PRs, issues, and CI status.
- **Non-code / waiting / ops threads:** Re-check the live condition, file, service, upstream release, or blocker that previously paused the thread.

Evaluate whether the work is still needed:

- Was this thread's PR or task already merged, shipped, or closed?
- Does the problem or goal still apply on the current default branch / live environment (not already fixed, removed, or obsoleted by newer architecture)?
- Has another PR, commit, or thread already solved or superseded it?
- Are there uncommitted or unmerged local changes that require the user's decision?

Choose **DROP** only when live evidence is clear and no unpreserved local work would be lost. Choose **CONTINUE** whenever the work is still needed, borderline, or has uncommitted local edits.

## Rename this thread on both paths

After the live check and before either path below, write a short title in the user's language that makes sense in the sidebar without opening the conversation. Name the specific subject and the problem or intended outcome. For example, use “修复手机切换网络后上传中断” instead of “跟进 PR #42”. Avoid generic catch-up labels, transient status, and private details.

In T3 Code call `t3_thread_update` with `action: "rename"` and the new `title`, omitting `threadId` for this thread. Check the returned title. Skip a redundant write if identical. If the goal cannot be established or renaming is unavailable or fails, continue the catch-up and briefly flag the limitation.

## 2A. DROP — close, clean up, settle

1. **Close owned GitHub items:** Close this thread's open PR(s) and obsolete issue(s) we created, with a concise one-line reason. If closing in favor of a teammate's *open* PR, leave the shared issue open for their PR to close and comment on their PR linking ours.
2. **Clean up by handle:** Stop only task-started processes/watchers by recorded handle, and call `unwatch_pull_request` if watching in T3 Code. Leave shared data, unhandled processes, and any user-owned dirty files untouched and note them.
3. **Settle:** Only if every close, comment, and cleanup step succeeded cleanly, call `t3_thread_organize` with `settle` as your final tool call in T3 Code, then explain in 2–3 lines what the user wanted, why no work remains, and what was closed or cleaned up. On any failure or unpreserved local change, leave the thread unsettled and report the blocker.

## 2B. CONTINUE — modernize and 15-second ELI5

1. **Modernize (code threads):**
   - Check base-branch changes since divergence for **conceptual conflicts** (changed APIs, moved/deleted paths, shifted invariants)—a clean git rebase does not prove the implementation still fits.
   - If the goal still holds but the implementation no longer fits, stop before pushing and describe the smallest credible rewrite in the summary.
   - Otherwise rebase onto the freshly fetched base: if the active worktree has uncommitted edits, leave those edits untouched (and use a disposable worktree if rebasing a clean remote PR branch). Verify intent with `git range-diff`, run focused checks for the touched area, and push PR branches with `--force-with-lease` against the pre-rebase head SHA.
   - For local-only branches with no PR, rebase only when clean; leave dirty edits untouched.
2. **15-second ELI5 (leave thread unsettled):**
   Summarize plainly so the user can scan it in ~15 seconds—no commit logs or diff play-by-play:
   - **What this is:** start with the concrete problem the user encountered and what they wanted to change. Explain unfamiliar terms on first use.
   - **Where it's at:** say what works now and what is still unverified. Include technical status only when it affects the next decision.
   - **What's left:** 1–3 concise bullets on real blockers or remaining work.
   - **Next step:** one concrete action or single decision, with your recommendation first.
