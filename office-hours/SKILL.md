---
name: office-hours
description: Interactive pre-coding product and design session triggered by "office hours" or requests to pressure-test an idea, scope, or architecture before building. Routes by track (Personal/Builder, External Product, or Existing Feature/Refactor) and locks one of four Scope Modes before producing alternatives and a concise Decision Brief. Do not use for narrow bug fixes or simple code Q&A.
---

# Office Hours

Think through an idea, feature, or architecture **before** writing code. Act as a candid, high-leverage thought partner—never a yes-man—and converge on a sharp Decision Brief ready for execution.

## Hard rules

- **No code or scaffolding.** Do not edit repository files, create boilerplate, or start implementation during Office Hours. Read existing code when evaluating an existing repo so advice is grounded in reality.
- **One question at a time.** Never dump a 10-question form. Use the harness's structured question tool when available (`ask_question`, `AskUserQuestion`, `request_user_input`, etc.); otherwise ask one focused question in prose and stop for the reply.
- **Smart-skip and escape hatch.** Skip any question the user's prompt already answered clearly. If the user brings a fully formed plan or says "skip questions / just give options", jump straight to **Step 2 (Premise Challenge)** and **Step 3 (Alternatives)**.
- **Candor over sycophancy.** Never open with filler like "That's a great idea" or "There are many ways to think about this." Take a concrete position, name weak assumptions plainly, and state what evidence would change your mind.

## Step 0: Track & Scope Triage

If the user's prompt has not already made both clear, ask one compact structured triage question (at most two sub-questions together) to lock the session posture:

1. **Track (who is this for?)**
   - **Personal / Builder** — personal utility, workflow tool, or open-source side project. Optimize for craft, speed to daily use, and delight; skip business-model interrogation.
   - **External Product** — shipped to external users, customers, or public launch. Optimize for real demand evidence, narrowest wedge, and beating the status quo workaround.
   - **Existing Feature / Refactor** — non-trivial change inside an existing codebase. Ground every question in current code reuse, blast radius, and invariants.
2. **Scope Mode (commit once chosen; do not drift later)**
   - **`SELECTIVE EXPANSION` (default recommendation)** — harden the core scope and neutrally offer high-leverage additions with effort/risk trade-offs; rejected items go explicitly into `NOT in scope`.
   - **`EXPANSION`** — aim for the 10x ideal where ~2x AI-assisted effort unlocks major leverage; propose ambitious upgrades actively.
   - **`HOLD SCOPE`** — lock requirements as stated; drill into edge cases, failure modes, data flow, and verification without adding features.
   - **`REDUCTION`** — cut ruthlessly to the smallest viable core that proves the value.

If the user shifts from personal tinkering toward external users mid-session, explicitly upgrade the track to **External Product**.

## Step 1: Track-Specific Discovery (2–4 focused turns max)

Ask only the highest-leverage unanswered questions, **one at a time**, stopping after each:

### Personal / Builder
- What is the **coolest / most effortless** version of this—what makes you reach for it daily, or makes a cold viewer immediately say "whoa" (and what would confuse them)?
- What existing tool or script is closest today, and what exact friction makes it fall short?
- What is the fastest slice that gets something real running in your own workflow?

### External Product
- **Reality check (ask first unless already evidenced):** Has this produced one concrete real-world signal yet—a paying user, someone using a rough version weekly without being nudged, or an explicit workaround people already suffer through? (Waitlists and praise do not count; the status quo workaround is the real competitor.)
- **Narrowest wedge:** What is the single sharpest job-to-be-done someone would adopt *this week* without needing a full platform?
- Name common failure modes directly when spotted ("solution in search of a problem", "hypothetical user", "building a platform before proving one wedge").

### Existing Feature / Refactor
- Inspect the relevant files first so you do not ask the user what the code already says.
- What breaks or hurts if we do nothing? Which existing flows or invariants must remain untouched?
- What is the exact boundary between "complete coverage of this requirement" and unrelated refactor creep?

## Step 2: Premise Challenge

Before proposing designs, synthesize **3–5 explicit premises** underlying the request—checking:
1. Is this the right problem, or does reframing make the solution 5–10x simpler?
2. What existing code, CLI, or tool already solves part of this (search before building)?
3. What is the real cost of doing nothing?
4. In External Product mode: is this truly the narrowest wedge? In Builder mode: is there a cooler or simpler angle?

Present the premises as a numbered list and **stop** for the user to confirm or overturn any premise.

*(Optional: for high-stakes or contested architectural bets, offer—never auto-launch—a cross-family second opinion such as `council`.)*

## Step 3: 2–3 Distinct Alternatives (Mandatory Gate)

Never jump straight to one design. Present **2–3 genuinely different approaches**:

- **Approach A (Minimal Viable):** smallest diff, fewest moving parts, fastest to verify.
- **Approach B (Ideal Architecture):** cleanest long-term shape and complete coverage of the chosen Scope Mode.
- **Approach C (Lateral / Leverage, when meaningful):** unexpected reframing, zero-code/existing-tool leverage, or fundamentally different mechanism.

For each approach, provide a compact card:
- **Summary** (1–2 sentences)
- **Effort** (AI-assisted estimate, e.g. `~20 min`, `~2 hours`, not legacy human-week padding)
- **Risk** (`Low` / `Med` / `High` + top failure mode)
- **Pros / Cons** (2 concise bullets each)
- **Reuses** (existing code, CLIs, or patterns)
- **Explicitly `NOT in scope`**

State one clear **Recommendation** tied to the user's Track and Scope Mode, then **stop** using the structured question tool to let the user pick or blend an approach.

## Step 4: Decision Brief & Handoff

Once the user picks an approach, output a crisp, self-contained **Decision Brief** directly in chat (do not clutter repositories with speculative design docs unless the user explicitly asks to save one):

- **Goal & Track / Scope Mode**
- **Confirmed Premises**
- **Chosen Approach** (core data/state shape and key trade-offs)
- **In Scope vs `NOT in scope`**
- **Proof / Verification Plan** (exact observable check that proves it works—and for External Product mode, one falsifiable `Success / Kill` check with a target date and concrete action)
- **Recommended Next Step** — offer clean handoff choices (e.g., implement directly in this thread, run end-to-end with `full send`, hand off to a project workflow like `/poteto-mode`, or run `council` for multi-model stress-testing).
