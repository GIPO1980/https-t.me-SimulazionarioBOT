# Shared Sync engine — verified implementation status

## Implemented in this branch

- `engine.py`: shared prompt/motion engine and canonical eight-character registry.
- `mouth_engine.py`: Italian grapheme-to-viseme preview; not an audio forced aligner.
- `providers/lipsync_bridge.py`: Rhubarb/OpenFaceFX cue-to-frame bridge, explicitly pending audio/visual QA.
- `sync_engine.py`: common frame clock and conflict-checked mouth/eyes/blink/expression/gesture/camera/audio-reference tracks.
- `test_vectors/fernand_dalio_first_sync_test.json`: first manual timing vector for Fernan, using the original audio reference.
- `CHARACTER_STYLE_HARMONIZATION.md`: common cartoon style contract and immutable-master workflow.
- `tools/audit_character_assets.py`: non-destructive file-integrity/dimension/hash audit.
- Zoom workflow generated a review set from approved references only; it is not an artistic style-conversion pass.

## Canonical market assignments — USER-LOCKED, IMMUTABLE

This mapping was explicitly fixed by the user. No assistant, agent, automated process, or secondary document may alter, reinterpret, swap, or “correct” it without the user's explicit approval. This rule takes precedence over stale notes, summaries, and inferred chronology.

- GIPO → FTSE MIB
- ErMao Vontry → FTSE Italia Mid Cap
- **IVO → S&P 500** (ID: `INDEX_SP500`)
- **Fernan Dalio → Dow Jones** (ID: `INDEX_DOW_JONES`)
- Stefan Inho → Nasdaq Composite
- Elena Aruttob → DAX 40
- George Colombo → EURO STOXX 50
- La Tranfa di Spade → transversal, no index

These assignments are definitive and may be changed only after explicit user approval specifically referring to this mapping. Generic requests to consolidate, clean up, update, or correct repository documentation do not authorize a change. These roles are narrative metadata only; they never alter real financial data or signals.

## Fernan — critical master gate

The approved first-layout image (bald crown, hair only at the sides) is **not currently archived** in the character folder. `rayDalio.jpeg` is a provisional reference showing hair on the crown and is not approved as the visual master.

Therefore:
- The shared Sync timeline and audio-reference test may run.
- Image-to-video rendering and zoom-variant generation for Fernan are blocked.
- The prompt engine fails closed for Fernan until the exact approved first-layout master is recovered and added without overwriting the provisional file.
- The visual pilot then needs mouth/eye anchor calibration, original-audio cue alignment, render, listening and frame-by-frame review.

## First Sync test — scope

The fixture uses manual, illustrative cue times at 24 fps. It verifies track merge, frame quantization, overlap conflict rejection and render gate metadata. It does **not** claim audio forced alignment, a rendered clip, or visually approved lip-sync.

## Remaining gates before SYNC_VERIFIED

1. Recover and archive the approved Fernan first-layout master.
2. Run Rhubarb on the original `COMBO_ODDDIOO.mp3` and inspect/repair cue timing.
3. Calibrate mouth/eye masks and anchors to that master.
4. Render and review mouth, eyes, expression and camera together.
5. Check original audio, duration, frame count and audio/video drift.
6. Repeat on a second distinct character, then all eight.

Only a human-reviewed, technically verified render may be marked `SYNC_VERIFIED`.
