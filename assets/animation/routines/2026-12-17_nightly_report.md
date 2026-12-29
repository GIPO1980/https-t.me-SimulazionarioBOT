# Nightly animation audit — 2026-12-17

## Scope and source snapshot
Read-only audit performed against `main` at commit `88800d3b0d0e56293ba81274675817928b9c608b` before any write.
Inspected:
- `assets/animation/sync_engine.py` blob `a8c955cdd6e2d7e70551228366aaf75a4b37dea2`
- `assets/animation/engine.py` blob `1909b47ea1059583ff0e3a2b98c182475bae37ed`
- `assets/animation/mouth_engine.py` blob `482592ac4a17a064ebc52b075bc7829291d0d5f6`
- `assets/animation/providers/lipsync_bridge.py` blob `5003a22a43c6f8ce7b603446f9d028c659c323be`
- `tests/test_animation_lipsync_bridge.py` blob `94868a62f5c5f7afba01ae4eac7ac2c2e7e4faeb`
- `tests/test_animation_sync_engine.py` blob `c6d5a2c137e50df27c921f8d1ff408755fb70787`
- `tests/test_animation_mouth_engine.py` blob `d10add3a8e48b0e576b914ab42bb2244a83216c`
- `tests/test_combo_builder.py` blob `a6c180fd323e45276c9cd2e785840b727fe53b3c`
- Character Bible, Sync status, production board, harmonization and evolution workflow.

## Confirmed source inventory
The recursive Git tree at the audited main commit contains:
- `ERMAO_ZERO_TITULI_V03_CUT.wav`, 80,204 bytes; Git blob SHA `c39d4b4cc237548644b5f18d2fa094f2bf2ac084`.
- `ERMAO_ZERO_TITULI_V03_CUT_NOTE.txt`, 383 bytes; Git blob SHA `4c6db2dcd2592a1d7b34a84ce0a66532b1d9b960`.
- `CASTsteamPunk_INTEGRATO.zip`, 8,224,511 bytes; Git blob SHA `c9cb169cadde0c0a5a260026020bda04bcc1926c`.
- ErMao's currently registered reference in `engine.py`: `assets/characters/ERMAO_VONTRY/Screenshot_2026-11-28-05-53-09-79_40deb401b9ffe8e1df2f1cc5ba480b12.jpg`.
- Fernan's `rayDalio.jpeg` is provisional; `engine.py` sets `master_approved=False` and the prompt engine blocks rendering.

The NOTE specifies PCM WAV mono, 24 kHz, 16-bit, source excerpt 2.88–4.55 s, retaining the second pronunciation, and explicitly says the cut is a candidate pending listening approval. These are NOTE claims, not a fresh binary ffprobe/listening result in this run.

The ZIP is confirmed present by its tree entry, but its binary contents could not be enumerated or visually inspected through the available text-only repository fetch. Therefore, any prior assertion that particular templates are inside it remains unverified in this run. No ZIP contents were extracted or copied.

## Concrete bridge defect
In `load_rhubarb_cues()`, the parser stores `previous = start` and only rejects a start earlier than the previous start. It does not compare the next cue start with the previous cue end. Consequently, monotonically ordered but overlapping intervals pass validation. It also checks `end < start`, allowing a zero-duration interval.

The current test named `test_rejects_overlapping_out_of_order_starts` only supplies descending starts (0.3 then 0.1); it does not cover monotonically ordered overlap. A regression test should use e.g. [0.0, 0.30) followed by [0.20, 0.40), and another should reject [0.2, 0.2).

No source or test was changed in this audit because a runnable local Python environment/CI dispatch was not available through the current GitHub read/write interface. The defect is recorded, not claimed fixed.

## Pipeline gates
- ErMao WAV and NOTE are present in repository root. Actual listening, pronunciation count, independent binary SHA-256, ffprobe and audio cue generation were not completed here.
- ErMao template candidate in the ZIP: not confirmed; archive extraction and image inspection remain pending.
- Fernan approved bald-crown master remains absent from the character folder; `rayDalio.jpeg` remains prohibited as master.
- No PNG sequence, contact sheet, MP4, GIF or ffprobe report was generated.
- No visual/audio QA was performed; Sync remains unverified. Only `DRAFT_MANUAL_CUES_NOT_AUDIO_ALIGNED` / `TIMECODED_PENDING_VISUAL_AUDIO_QA` are valid pending states.

## Free tool research (not imported)
- Pencil2D: repository `pencil2d/pencil`, GPL-2.0, stable v0.7.2; suitable for hand-drawn bitmap/vector frame animation. Source: https://github.com/pencil2d/pencil and https://github.com/pencil2d/pencil/releases/tag/v0.7.2
- Synfig: repository `synfig/synfig`, release v1.5.3 surfaced; GPL family, suitable for vector/keyframe interpolation. Source: https://github.com/synfig/synfig/releases/tag/v1.5.3
- OpenToonz: repository `opentoonz/opentoonz`, v1.8.0 and nightly 2026-12-16 surfaced. License compatibility and media/asset terms still need review before adoption; not imported. Source: https://github.com/opentoonz/opentoonz
No third-party asset was imported.

## Resource and execution accounting
This was a remote source audit and documentation write, not a local render. CPU/GPU time, peak RAM, image generation/assembly time and output media sizes are therefore not applicable/not measured. No test suite was executed and no workflow run is claimed.

## Next actions
1. Retrieve the ZIP bytes in a local/Termux environment and inspect its central directory; extract candidate templates to a new versioned staging path only.
2. Compare ErMao template against the registered character reference and the canonical muscular/blue-costume specification; do not promote without visual approval.
3. Listen to the original cut and count utterances; independently run ffprobe and SHA-256 locally.
4. Add the two missing Rhubarb regression cases, fix interval validation, then run bridge tests before accepting the change.
5. Produce numbered frames and contact sheet from an approved template; render MP4 only after cue and identity checks.
