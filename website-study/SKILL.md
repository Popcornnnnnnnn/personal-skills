---
name: website-study
description: Study how a reference website feels in use and build an original version of its interactions. Use for requests to explain what makes a site work, reproduce an interaction, or compare a candidate with a live reference on laptop and phone.
---

# Website Study

Turn a reference into a sequence someone else can replay. For each important moment, record the starting state, the visitor's action, the visible response, and how the visitor leaves or repeats it.

## Observe

1. Identify the visitor's goal and the interaction that makes the reference worth studying. Use the requested scope and state any assumptions that change the comparison. When rebuilding a third-party interface, use original or authorized assets and a distinct visual identity. Keep private studies private.
2. Open the reference and perform the actual actions. Record viewport dimensions, input method, and any settings that materially affect the result. Match those conditions when comparing the candidate. Use the authorized browser and keep unrelated tabs intact.
3. Sample the important states, including the opening, movement, release, forward and reverse scroll, touch controls, and a navigation round trip where relevant. Use screenshots for layout and checkpoints. Replay gestures or capture motion for timing, inertia, and release. Label archives, emulated touch, and physical-device tests accurately.
4. Explain which visible cue makes each moment work. Identify what holds the eye, what moves, when the sequence hands off, and how the visitor recovers. Treat the site's hidden implementation as unknown unless you have direct evidence.

For a study or comparison, deliver the findings and reusable decisions. Include a build or edits when the request calls for them. Use the [study brief](references/study-brief.md) for the comparison and acceptance checks.

## Build and verify

1. Build the smallest complete version of the main interaction before adding secondary sections. Choose what drives each state, such as pointer position, scroll progress, or a control. Keep the visual anchor stable when it helps show the change. Include release, repeat, and recovery.
2. Compose laptop and phone around the same visitor task. Give touch a usable interaction and include keyboard and reduced-motion paths where relevant. Match the role of the reference's transitions while keeping the candidate's own content and design.
3. Compare both pages with the recorded actions. Use equivalent scroll positions or normalized progress for each section. Check reverse motion, actual destination selection, and the scroll and focus on return. Test the real deliverable as well as any embedded preview when their behavior differs.
4. If independent review is requested, freeze the candidate and give each reviewer the same tasks, conditions, and evidence. Use Council only when requested. Keep prior scores and the threshold out of blind briefs. Reproduce disputed findings before editing. Preserve submitted scores, report missing coverage, and request a fresh review for material revisions when authorized.
5. Package the reusable inputs and the tested output. Include the build command, asset and license dependencies, and a way to identify the reviewed version when needed. Put deliverables in durable storage. Verify that the recipient can open the copy from their device or an agreed private preview.

Report the mechanisms that explain the experience, the largest verified differences, and the limits of the evidence. Apply a numerical threshold only when the user requested one.
