"""Deterministic reusable camera zoom profiles for character animation.

Coordinates are normalized (0..1). Scale 1.0 is the full source frame;
larger values crop in around the selected anchor. Zoom-out reverses the same
profile, so the pair is guaranteed to return to the identical source framing.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Literal


@dataclass(frozen=True)
class ZoomProfile:
    name: str
    scale: float
    anchor_x: float = 0.5
    anchor_y: float = 0.42
    easing: Literal["smooth", "fast", "slow"] = "smooth"


ZOOM_PROFILES = {
    "face_close": ZoomProfile("face_close", 1.45, 0.5, 0.38, "smooth"),
    "extreme_face": ZoomProfile("extreme_face", 1.85, 0.5, 0.36, "slow"),
    "bust_emphasis": ZoomProfile("bust_emphasis", 1.20, 0.5, 0.46, "smooth"),
    "reaction_punch": ZoomProfile("reaction_punch", 1.60, 0.5, 0.38, "fast"),
    "reveal_pullback": ZoomProfile("reveal_pullback", 1.38, 0.5, 0.43, "slow"),
    "context_focus": ZoomProfile("context_focus", 1.12, 0.5, 0.45, "smooth"),
}


def _ease(t: float, kind: str) -> float:
    t = min(1.0, max(0.0, t))
    if kind == "fast":
        return 1.0 - (1.0 - t) ** 3
    if kind == "slow":
        return t * t * t
    return t * t * (3.0 - 2.0 * t)


def camera_transform(
    profile: str,
    frame_index: int,
    frame_count: int,
    direction: Literal["in", "out"] = "in",
) -> dict[str, float]:
    """Return scale and normalized anchor for one frame of a zoom move."""
    if profile not in ZOOM_PROFILES:
        raise ValueError(f"Unknown zoom profile: {profile}")
    if frame_count < 2:
        raise ValueError("frame_count must be at least 2")
    if not 0 <= frame_index < frame_count:
        raise ValueError("frame_index must be inside the sequence")
    if direction not in ("in", "out"):
        raise ValueError("direction must be 'in' or 'out'")

    item = ZOOM_PROFILES[profile]
    progress = frame_index / (frame_count - 1)
    eased = _ease(progress, item.easing)
    scale = 1.0 + (item.scale - 1.0) * eased
    if direction == "out":
        scale = item.scale - (item.scale - 1.0) * eased
    return {
        "scale": round(scale, 6),
        "anchor_x": item.anchor_x,
        "anchor_y": item.anchor_y,
    }
