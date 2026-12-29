# Open-source resource registry — 2026-12-01

| Resource | Source | License | Version observed | Compatibility | Status |
|---|---|---|---|---|---|
| Rhubarb Lip Sync | https://github.com/DanielSWolf/rhubarb-lip-sync | MIT | v1.14.0 (03 Apr 2026) | Existing `lipsync_bridge.py` expects Rhubarb JSON `mouthCues`; executable required | Candidate, not imported |
| OpenFaceFX | https://github.com/OpenFaceFX/OpenFaceFX | MIT | PyPI 0.24.0 (30 Jul 2026) / repository updated 05 Sep 2026 | Existing bridge expects `python -m openfacefx from-cues` and `openfacefx.track` v1 | Candidate, not imported |
| FFmpeg | https://ffmpeg.org/ | LGPL/GPL depending on build and enabled components | Runtime version not available in this run | Required for 640x360 H.264/AAC mux and ffprobe validation | Tool prerequisite, not executed |

## Rules
- No binary or asset was imported during this run.
- License status was recorded from project/repository pages; dependency notices must be retained if any component is later vendored.
- The project remains free-only: no paid credits, subscriptions or upgrades.
- Compatibility is provisional until the exact executable versions are installed and the project tests pass.
