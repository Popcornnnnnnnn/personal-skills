# Study brief

Write the replay brief before building; run the exact same steps against reference, candidate, and final handoff.

## Scope

Record: reference URL, in-scope journeys/destination views, required scene order/transitions/defining behaviors, adaptable areas, allowed assets/fidelity/preview surface, agreed laptop viewports + browser + inputs (mouse/trackpad/keyboard) + motion/sound settings, and exact tested candidate version/URL.

## Universal replay

Keep beats in cold-arrival visitor order, logging starting state, exact input, expected visible/audible response, settle/return state, reference evidence, and candidate result (`pass` | `fail` | `unverified`).

- **Calibrate input & active rendering first:** Confirm the test surface delivers real `wheel`/pointer events (direct scroll-position jumps can bypass handlers) and active frames (background tabs can stall—rerun in an active task-owned tab or mark motion timing `unverified`). Label keyboard/mouse/trackpad/browser inputs separately.
- **Boundaries & follow-through:** Test short steps on both sides of transitions (when controls first appear and after motion settles) plus realistic follow-through from cold arrival, pausing midway for cues, contrast, and label clearing. Open destination views at the narrowest agreed laptop width.

| Moment | Action to replay | Evidence |
| --- | --- | --- |
| First use & composition | Open cold, inspect focal subject/controls, start primary action | Crop, hierarchy, first feedback, fixed/moving layers |
| Pointer | Move/drag with mouse or trackpad, release/leave, repeat, resume scroll | Response, delay, settling, recovery |
| Scroll handoff & ending | Traverse every scene, reverse, repeat input at end (follow progress rail) | Layer order, pin/release, jumps/skips, rail travel, end behavior (stop/advance/loop) |
| Navigation & recovery | Use visible entries; cycle `Tab`/`Shift+Tab` inside every modal, close it; test `Tab`, `Back`, direct links | Real destinations, modal focus trap, restored scene & opener focus, no hidden layer interception |
| Sound (if present) | Observe arrival & first gesture, replay cues, test mute/volume | Trigger, playback, layers, cue timing, fades, control effect |

## Conditional modules

- **Scroll/Canvas/3D & looping finales:** Verify real `wheel`/pointer delivery. For looping finales, start at finale, scroll past last stop to verify arrival without route change, reverse back to finale, and compare landmarks/controls at matching handoffs in both directions.
- **Galleries & overlapping controls:** Test mouse/trackpad/keyboard controls at entry and after settling; confirm horizontal travel, actionable overlapping buttons, and resumed page scroll on exit.
- **Sound & spatial audio:** Track **control state**, **measured playback/mute**, and **audible listening comparison** separately under identical inputs/pauses (settled ambience, gesture cue, release). Preserve stereo/spatial channels before comparing width/location; label listening `unverified` if surface lacks audio.

## Handoff & independent review

- Replay the full journey from cold arrival on the frozen handoff build; fix material gaps and re-verify adjacent handoffs. Verify on the intended device/surface and report any missing checks.
- Share identical replay, surfaces, priorities, and frozen build with all reviewers; retest disputed blockers under matching inputs. For `Council N`, omit target/prior scores from blind briefs—every authorized voter must reach `N/10` on the same build in the same round with blockers resolved; honor round limits and report unmet/unverified targets honestly.
- After a consequential fix, save symptom, evidence, cause, and a short reusable replay in that study's records.
