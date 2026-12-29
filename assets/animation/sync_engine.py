"""Shared timebase and conflict-checked track compositor for SIMULazionario.

This creates a deterministic editorial/animation timeline. It does NOT perform
forced audio alignment, render frames, or certify visual lip-sync; those remain
separate provider and QA steps.
"""
from __future__ import annotations

import argparse
import json
import math
from pathlib import Path
from typing import Any

from assets.animation.engine import CHARACTERS

TRACKS = frozenset({
    "mouth", "eyes", "blink", "expression", "gesture", "camera", "audio"
})
SYNC_STATUS_DRAFT = "DRAFT_MANUAL_CUES_NOT_AUDIO_ALIGNED"
SYNC_STATUS_TIMECODED = "TIMECODED_PENDING_VISUAL_AUDIO_QA"


def _frame_start(seconds: float, fps: int) -> int:
    return max(0, math.ceil(seconds * fps - 1e-9))


def _frame_end_exclusive(seconds: float, fps: int) -> int:
    return max(0, math.ceil(seconds * fps - 1e-9))


def build_sync_timeline(
    character: str,
    duration_seconds: float,
    events: list[dict[str, Any]],
    fps: int = 24,
    audio_reference: str | None = None,
    sync_status: str = SYNC_STATUS_DRAFT,
) -> dict[str, Any]:
    """Merge independent tracks on one frame clock and reject same-channel conflicts."""
    key = character.upper()
    if key not in CHARACTERS:
        raise ValueError(f"Unknown character profile: {character}")
    if not math.isfinite(duration_seconds) or duration_seconds <= 0:
        raise ValueError("duration_seconds must be finite and positive")
    if not 1 <= fps <= 120:
        raise ValueError("fps must be between 1 and 120")
    if sync_status not in {SYNC_STATUS_DRAFT, SYNC_STATUS_TIMECODED}:
        raise ValueError("Unrecognized sync status; visual approval cannot be self-assigned")

    frame_count = math.ceil(duration_seconds * fps)
    prepared = []
    occupied: dict[str, list[tuple[int, int, str]]] = {}
    for position, event in enumerate(events):
        track = str(event.get("track", "")).lower()
        if track not in TRACKS:
            raise ValueError(f"Unsupported track at event {position}: {track!r}")
        start, end = float(event.get("start", -1)), float(event.get("end", -1))
        if not math.isfinite(start) or not math.isfinite(end) or start < 0 or end <= start:
            raise ValueError(f"Invalid event interval at event {position}")
        if end > duration_seconds + 1e-8:
            raise ValueError(f"Event {position} ends after timeline duration")
        if "value" not in event:
            raise ValueError(f"Event {position} has no value payload")

        f0 = _frame_start(start, fps)
        f1 = min(frame_count, _frame_end_exclusive(end, fps))
        if f1 <= f0:
            f1 = min(frame_count, f0 + 1)
        channel = str(event.get("channel", track))
        for old0, old1, old_label in occupied.setdefault(channel, []):
            if f0 < old1 and old0 < f1:
                raise ValueError(
                    f"Overlapping events on channel {channel!r}: "
                    f"{old_label} and event {position}"
                )
        occupied[channel].append((f0, f1, f"event {position}"))
        prepared.append({
            "event_id": str(event.get("id", f"{track}-{position:03d}")),
            "track": track,
            "channel": channel,
            "start_seconds": round(start, 6),
            "end_seconds": round(end, 6),
            "start_frame": f0,
            "end_frame_exclusive": f1,
            "value": event["value"],
        })

    prepared.sort(key=lambda e: (e["start_frame"], e["track"], e["event_id"]))
    profile = CHARACTERS[key]
    return {
        "schema": "simulazionario.sync_timeline",
        "schema_version": 1,
        "character": key,
        "index": profile.get("index"),
        "market_role": profile.get("market_role", "Ruolo narrativo trasversale."),
        "master_reference": profile["reference"],
        "master_reference_status": profile.get("reference_status", "APPROVED_MASTER"),
        "render_allowed": profile.get("master_approved", True),
        "audio_reference": audio_reference,
        "fps": fps,
        "duration_seconds": round(duration_seconds, 6),
        "frame_count": frame_count,
        "frame_interval": "[start_frame, end_frame_exclusive)",
        "tracks": sorted(TRACKS),
        "events": prepared,
        "sync_status": sync_status,
        "qa_required": [
            "verify master identity and graphic continuity",
            "listen to the original audio and check cue timing",
            "inspect mouth, eyes, expressions and camera together",
            "check final audio/video drift before marking verified",
        ],
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, required=True, help="JSON with character, duration_seconds, events")
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--fps", type=int, default=24)
    args = parser.parse_args()
    payload = json.loads(args.input.read_text(encoding="utf-8"))
    timeline = build_sync_timeline(
        payload["character"], payload["duration_seconds"], payload["events"],
        fps=args.fps, audio_reference=payload.get("audio_reference"),
        sync_status=payload.get("sync_status", SYNC_STATUS_DRAFT),
    )
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(timeline, ensure_ascii=False, indent=2) + chr(10), encoding="utf-8")
    print(f"Timeline generated: {args.output} ({timeline['frame_count']} frames; {timeline['sync_status']})")


if __name__ == "__main__":
    main()
