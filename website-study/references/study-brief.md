# Study brief

Write the replay before building. Use the same steps to compare the reference, candidate and final handoff.

## Scope

- Reference URL, in-scope journeys and destination views
- Required scene order and how the visitor moves between scenes. Identify defining behaviors and where the design can adapt.
- Allowed assets, visual fidelity, distribution scope and intended preview surface
- Laptop and phone viewport sizes, browser, input type and relevant motion or sound settings
- Candidate URL or file and identifier for the exact version tested

## Replay

For each required beat, give the starting state, exact visitor input, expected visible or audible response, settle or return state, and reference evidence. Record the candidate result as pass, fail, or unverified with evidence. Keep the order from cold arrival to the ending. Use equivalent section progress if the sites differ in length. At a transition where a control appears, make short input steps on both sides of the boundary. Try each expected input when the control first looks usable and again after motion settles. For a touch carousel, swipe sideways as soon as the arrows appear, before scrolling farther. Repeat with slight vertical drift at the start and check that the carousel keeps its scene.

Check each reference image for the intended scene and state. A loaded asset or nonblank frame can still precede the settled UI. First confirm the test surface can drive a known transition with the required input. A command that changes the document scroll position can skip the wheel handler that drives a canvas scene. Confirm actual wheel or touch delivery and the resulting state. Calibrate the input distance before relying on a fixed number of steps. If that input is unavailable, use an authorized surface that supports it or mark the check unverified. Label keyboard, mouse, emulated touch, and physical touch separately.

Replay defining handoffs with typical visitor input as well as short steps. For example, start a normal phone swipe from a settled project and check the scene where it lands. Pause where the gesture leaves the visitor, including midway through a transition, and inspect what describes their position and what they can do next. Check that the focal subject stands out from the background and that outgoing labels clear before they interfere with the next scene. Record crops, jumps and skipped beats during through-travel. A chapter shortcut can help revisit a scene for comparison.

For consecutive handoffs, begin at cold arrival and continue from each actual landing. Check that the next ordinary gesture reaches a recognizable state. Revisit from a chapter shortcut or direct link to isolate a difference. Record both starting states if they produce different outcomes.

Open the destination views at the narrowest supported phone width. Check whether artwork, copy, and fixed controls stay legible and usable at entry and after scrolling. If artwork responds to touch, replay a reading swipe and a gesture on the artwork separately.

Check frame delivery before rating animation smoothness or timing. If input reaches a background tab and the scene stays still, repeat the check in an active, task-owned tab where permitted. If the renderer still stalls, rerun it on a supported surface or record motion timing as unverified. A settled frame can still support a composition comparison.

| Moment | Action to replay | Evidence to capture |
| --- | --- | --- |
| First use and composition | Open cold, inspect the focal subject and controls, and start the primary action | Crop, hierarchy, first feedback, fixed and moving layers |
| Pointer and touch | Sweep or drag, release, repeat, and resume scrolling. On touch, start a swipe on a visible button that overlaps the gesture area. | Response, delay, settling, and distinct vertical or horizontal gesture outcomes |
| Scroll handoff and ending | Travel through each scene, reverse, and use the same input at the end. If a progress rail is visible, follow the marker from the start to the last stop. | Layer order, pin and release, the marker's travel along the rail, and whether continued scroll stops, advances, or loops |
| Navigation and recovery | Use each visible entry, including during camera motion when it appears actionable. Cycle Tab and Shift+Tab inside any modal, use its close actions, then try Tab, Back, and direct links. | Real destinations with matching labels and symbols, focus within the open modal, restored scene and opener focus after closing, and hidden layers that can still intercept input |
| Sound | Observe arrival and first gesture, replay scene changes and cues, then try mute or volume | Trigger, playback, layers, cue timing, fades and the effect of controls |

For example, an exhibit’s last scene may loop to arrival on continued downward scroll. Start at the finale, scroll past its last stop, observe arrival without a route change, then reverse back to the finale. Pause at the same point of the handoff in each direction and check that scene overlap, landmarks, and visible controls match the brief. Replay the equivalent touch gesture on phone. Record a separate return button as an additional action.

For sound, record control state, measured output or mute, and a listening comparison individually. Check relevant cues against their triggers on laptop and phone. A rendered signal can verify playback and mute. For listening, record both sites from the same verified state with the same inputs and pauses. Include the settled ambience, the cue during the gesture or hold, and the release. Compare each cue against its own ambient level as well as listening across the two mixes. Label listening as unverified when the surface cannot deliver audio, and identify any recording that captures only part of the mix.

When the reference uses stereo or spatial sound, verify that the capture preserves its channels before comparing width or location. Repeat matched cues when timing or levels vary across runs and report the spread.

## Ready to hand over

- Run the complete replay on the frozen handoff build from the visitor’s entry point. Fix material gaps and verify the affected action, return state and adjacent handoffs again.
- Open the exact preview or file from the intended device or an agreed surface. Preserve the reusable source, assets and build instructions.
- If a required check remains blocked, state which input or evidence is missing and what was verified independently.

## Independent review and iteration

Share the replay, supported input surfaces, acceptance priorities and same frozen build with every reviewer. Ask which checkpoints they reached and how. Retest disputed blockers with the same input and starting state where possible. If a blocker persists on only one surface, report that scope.

When scoring is requested, set the rubric and required coverage before sending the brief. Summarize comparable scores from matched coverage and report individual votes and gaps. Keep partial checks visible as unverified. For `Council N`, omit the target and earlier scores from blind briefs. Every authorized voter must reach N out of 10 on the same build in the same round, with the required checks verified and blockers resolved. Fix verified defects, rerun the replay, and request a fresh review after material changes. Follow the user’s round limit or the Council default, and report an unmet or unverified target accurately.

After a consequential fix or check, save the symptom, evidence, confirmed cause or limit, and a short replay that another study could use. Keep project-specific assets and scores in that study’s records.
