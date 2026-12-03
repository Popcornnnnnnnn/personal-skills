# Study brief

Write the replay before building. Use the same steps to compare the reference, candidate, and final handoff.

## Scope

- Reference URL, in-scope journeys, and destination views
- Required scene order, transitions, defining behaviors, and where the design can adapt
- Allowed assets, visual fidelity, distribution scope, and intended preview surface
- Laptop and phone viewport sizes, browser, input types, and relevant motion or sound settings
- Candidate URL or file and identifier for the exact version tested

## Universal replay

Keep beats in visitor order from cold arrival to the ending (using equivalent section progress when sites differ in length). For each beat, record the starting state, exact visitor input, expected visible or audible response, settle/return state, reference evidence, and candidate result (`pass`, `fail`, or `unverified` with evidence).

- **Verify test-surface input and frame delivery first:** Confirm the surface actually drives a known transition with the required input (changing document scroll position directly can bypass wheel handlers) and calibrate input distance before relying on fixed step counts. Label keyboard, mouse, emulated touch, and physical touch separately. If a required input or audio path is unsupported, use an authorized surface that supports it or mark the check `unverified`.
- **Confirm settled states and active rendering:** A loaded asset or nonblank frame can precede the settled UI—check each reference capture for the intended scene and state. Before rating motion smoothness or timing, verify frame delivery; if a background tab stalls, rerun in an active task-owned tab where permitted, switch to a supported surface, or record motion timing as `unverified` (a settled frame can still support composition checks).
- **Test boundaries and realistic follow-through:** At transitions where controls appear, test short steps on both sides of the boundary—both when a control first looks usable and after motion settles. Replay defining handoffs with typical visitor input as well as short steps, pausing midway to verify position cues, next actions, subject/background contrast, and clean clearing of outgoing labels. For consecutive handoffs, continue from each actual landing from cold arrival; use chapter shortcuts or direct links only to isolate differences, recording both starting states if outcomes diverge.
- **Check narrowest supported phone views:** Open destination views at the narrowest supported phone width and verify artwork, copy, and fixed controls stay legible and usable at entry and after scrolling.

| Moment | Action to replay | Evidence to capture |
| --- | --- | --- |
| First use and composition | Open cold, inspect focal subject and controls, and start the primary action | Crop, hierarchy, first feedback, fixed and moving layers |
| Pointer and touch | Sweep or drag, release, repeat, and resume scrolling | Response, delay, settling, and distinct vertical vs. horizontal gesture outcomes |
| Scroll handoff and ending | Travel through each scene, reverse, and repeat the same input at the end (following any visible progress rail from start to last stop) | Layer order, pin/release, crops/jumps/skipped beats, rail travel, and end behavior (stop, advance, or loop) |
| Navigation and recovery | Use each visible entry (including while moving when actionable); cycle `Tab` and `Shift+Tab` inside every modal, trigger its close actions, then test `Tab`, `Back`, and direct links | Real destinations with matching labels/symbols, focus trapped inside open modal, restored scene and opener focus after closing, and no hidden layers intercepting input |
| Sound (if present) | Observe arrival and first gesture, replay scene changes and cues, then test mute/volume | Trigger, playback, layers, cue timing, fades, and control effect |

## Conditional modules (apply only when present)

### Scroll-driven, Canvas, or 3D scenes & looping finales
- Confirm real `wheel` / touch event delivery to the canvas rather than document scroll jumps.
- When an exhibit loops from finale back to arrival on continued downward scroll, start at the finale, scroll past the last stop to verify arrival without a route change, then reverse back to the finale. Pause at matching handoff points in both directions to compare overlap, landmarks, and visible controls; replay the equivalent touch gesture on phone and record any separate return button as its own action.

### Touch carousels & overlapping controls
- Swipe sideways as soon as carousel controls appear, before scrolling farther, and repeat with slight vertical drift at the start to verify the carousel holds its scene.
- Start a touch swipe directly on any visible button overlapping the gesture area; if artwork responds to touch, replay a reading swipe and an artwork gesture separately.

### Sound & spatial audio
- Record **control state**, **measured playback or mute** (e.g., rendered signal), and **audible listening comparison** separately; check cues against triggers on both laptop and phone.
- For listening comparisons, record both sites from the same verified state with identical inputs and pauses, covering settled ambience, cue during gesture/hold, and release; compare each cue against its own ambient level and across both mixes. Label listening `unverified` when the surface cannot deliver audio, and note any partial-mix recording.
- For stereo or spatial audio, verify the capture preserves channels before comparing width or location; repeat cues whose timing or levels vary and report the spread.

## Ready to hand over

- Run the complete replay on the frozen handoff build from the visitor's entry point. Fix material gaps and re-verify the affected action, return state, and adjacent handoffs.
- Open the exact preview or file on the intended device or an agreed authorized surface. Preserve reusable source, allowed assets, and build instructions.
- If a required check remains blocked, state which input or evidence is missing alongside what was verified independently.

## Independent review and iteration

- Share the replay, supported input surfaces, acceptance priorities, and the same frozen build with every reviewer. Ask which checkpoints they reached and how; retest disputed blockers with matching input and starting state, and report single-surface scope when a blocker only appears on one surface.
- When scoring is requested, set the rubric and required coverage upfront. Summarize comparable scores from matched coverage, report individual votes and gaps, and keep partial checks visible as `unverified`.
- For `Council N`, omit the target score and earlier scores from blind briefs. Every authorized voter must reach `N/10` on the same build in the same round with required checks verified and blockers resolved. Fix verified defects, rerun the replay, and request a fresh review after material changes; honor the user's round limit or Council default, and report unmet or unverified targets accurately.
- After a consequential fix or check, save the symptom, evidence, confirmed cause or limit, and a short reusable replay. Keep project-specific assets and scores in that study's own records.
