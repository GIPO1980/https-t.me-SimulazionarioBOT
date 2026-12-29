"""Reusable phoneme/viseme planning layer for SIMULazionario.

This is a deterministic grapheme-to-viseme *draft* for Italian, not a forced
aligner. Accurate word timing requires supplied audio and a phonetic aligner.
The output is language-tagged so additional language frontends can share the
same character-specific viseme renderer.
"""
from __future__ import annotations

from dataclasses import dataclass, asdict
import re
from typing import Iterable


# Shared visual mouth inventory. Visemes deliberately group phonemes that look
# alike; this reduces sprites and avoids false precision.
VISEME_MAP = {
    "REST": "REST", "M": "CLOSED", "B": "CLOSED", "P": "CLOSED",
    "F": "TEETH_LIP", "V": "TEETH_LIP",
    "A": "OPEN_A", "E": "OPEN_E", "I": "NARROW_I",
    "O": "ROUND_O", "U": "ROUND_U",
    "W": "ROUND_U", "Y": "NARROW_I",
    "L": "TONGUE", "N": "TONGUE", "T": "TONGUE",
    "D": "TONGUE", "S": "SIBILANT", "Z": "SIBILANT",
    "C": "SIBILANT", "G": "BACK_TONGUE", "K": "BACK_TONGUE",
    "Q": "BACK_TONGUE", "R": "TONGUE", "H": "REST",
    "J": "NARROW_I", "X": "BACK_TONGUE",
}

# Italian digraphs are resolved before single letters. Output remains a
# coarse animation plan; audio alignment can later replace cue timestamps.
GRAPHEME_RULES = (
    ("GLI", "L"), ("GNI", "N"), ("SCI", "S"), ("SCE", "S"),
    ("CHI", "K"), ("CHE", "K"), ("GHI", "G"), ("GHE", "G"),
    ("CI", "C"), ("CE", "C"), ("GI", "G"), ("GE", "G"),
    ("QU", "Q"), ("GN", "N"),
)

@dataclass(frozen=True)
class MouthCue:
    start: float
    end: float
    phoneme_group: str
    viseme: str
    token: str = ""

    def to_dict(self) -> dict:
        return asdict(self)


def normalize_text(text: str) -> str:
    return re.sub(r"[^A-ZÀ-Ü' ]+", " ", text.upper()).strip()


def grapheme_groups(text: str, language: str = "it") -> list[str]:
    """Convert text into coarse grapheme groups; language frontends are pluggable."""
    if language.lower().split("-")[0] != "it":
        raise ValueError(f"No grapheme frontend registered for language: {language}")
    s = normalize_text(text).replace("À", "A").replace("È", "E").replace("É", "E")
    s = s.replace("Ì", "I").replace("Ò", "O").replace("Ù", "U")
    groups: list[str] = []
    i = 0
    while i < len(s):
        if s[i] == " ":
            groups.append("REST")
            i += 1
            continue
        matched = False
        for spelling, group in GRAPHEME_RULES:
            if s.startswith(spelling, i):
                groups.append(group)
                i += len(spelling)
                matched = True
                break
        if matched:
            continue
        ch = s[i]
        groups.append(ch if ch in VISEME_MAP else "REST")
        i += 1
    return groups


def draft_cues(text: str, duration_seconds: float, language: str = "it") -> list[MouthCue]:
    """Build proportional preview cues. Do not label these audio-synchronized."""
    if duration_seconds <= 0:
        raise ValueError("duration_seconds must be positive")
    groups = grapheme_groups(text, language)
    if not groups:
        return []
    # Keep short rests; weight open vowels slightly more for visual readability.
    weights = [1.35 if g in {"A", "E", "I", "O", "U"} else
               1.8 if g == "REST" else 1.0 for g in groups]
    total = sum(weights)
    cursor = 0.0
    cues = []
    for group, weight in zip(groups, weights):
        start = cursor
        cursor += duration_seconds * weight / total
        cues.append(MouthCue(round(start, 4), round(cursor, 4), group,
                             VISEME_MAP.get(group, "REST")))
    cues[-1] = MouthCue(cues[-1].start, round(duration_seconds, 4),
                         cues[-1].phoneme_group, cues[-1].viseme)
    return cues


def cues_from_phonemes(phonemes: Iterable[tuple[float, float, str]]) -> list[MouthCue]:
    """Convert externally aligned (start,end,phoneme) tuples into shared visemes."""
    result = []
    for start, end, phoneme in phonemes:
        key = phoneme.upper()
        group = key if key in VISEME_MAP else "REST"
        result.append(MouthCue(float(start), float(end), key,
                              VISEME_MAP.get(group, "REST")))
    return result
