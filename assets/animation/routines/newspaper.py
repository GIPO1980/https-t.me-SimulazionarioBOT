"""Shared three-newspaper editorial routine for SIMULazionario."""
from __future__ import annotations

from dataclasses import dataclass
from typing import List

from assets.animation.engine import AnimationRequest, build_prompt

NEWSPAPERS = {
    "GIPO": {
        "title": "LeSòle24ore",
        "asset": "assets/animation/props/newspapers/lesole24ore.svg",
        "inspiration": "Il Sole 24 Ore",
        "design": (
            "a broadsheet financial newspaper with a clearly readable masthead "
            "LeSòle24ore, a restrained Italian business-news layout, dense "
            "financial columns and market tables"
        ),
        "reaction": "GIPO starts focused, raises his eyebrows at a surprising market headline, then looks thoughtfully toward camera",
        "order": 1,
    },
    "DONROPLI_IVO": {
        "title": "PorcLeMonde",
        "asset": "assets/animation/props/newspapers/porclemonde.svg",
        "inspiration": "Le Monde",
        "design": (
            "a broadsheet newspaper with the clearly readable masthead "
            "PorcLeMonde, a French newspaper-inspired editorial layout, "
            "prominent headline and visible financial charts below the masthead"
        ),
        "reaction": "IVO reads with skeptical concentration, pauses with a puzzled expression, then gives a dry, knowing look toward camera",
        "order": 2,
    },
    "FERNAN_DALIO": {
        "title": "MdF",
        "asset": "assets/animation/props/newspapers/mdf.svg",
        "inspiration": "Milano Finanza",
        "design": (
            "a compact financial newspaper with the clearly readable masthead "
            "MdF, a layout inspired by Italian financial press, market columns "
            "and compact stock-market tables"
        ),
        "reaction": "Fernan reads confidently, becomes visibly concerned by a headline, then settles into a calculating expression toward camera",
        "order": 3,
    },
}


@dataclass(frozen=True)
class NewspaperShot:
    character: str
    newspaper: str
    inspiration: str
    design: str
    reaction: str
    asset: str
    order: int
    duration_seconds: int = 4


def newspaper_sequence() -> List[NewspaperShot]:
    """Return canonical sequence GIPO -> IVO -> Fernan."""
    return [
        NewspaperShot(
            character=character,
            newspaper=data["title"],
            inspiration=data["inspiration"],
            design=data["design"],
            reaction=data["reaction"],
            asset=data["asset"],
            order=data["order"],
        )
        for character, data in sorted(
            NEWSPAPERS.items(), key=lambda item: item[1]["order"]
        )
    ]


def build_newspaper_request(shot: NewspaperShot) -> AnimationRequest:
    """Create one reusable shot request for the shared animation engine."""
    scene = (
        "A consistent editorial studio desk scene. The character is positioned "
        "naturally behind a desk with one physical newspaper. "
        f"The newspaper is {shot.design}. The masthead must read exactly "
        f"'{shot.newspaper}' and must not be replaced by another brand. "
        "Keep other text small and non-legible rather than inventing financial "
        "facts. No extra newspapers, no real-publisher logos, no additional "
        "people. This is one shot in a three-shot sequence; maintain the same "
        "desk, camera angle, lighting and scale across the three separate clips."
    )
    return AnimationRequest(
        character=shot.character,
        motion="MOV_READ_NEWSPAPER",
        scene=scene,
        duration_seconds=shot.duration_seconds,
    )


def build_newspaper_prompt(shot: NewspaperShot) -> str:
    """Build the complete prompt for one assigned newspaper shot."""
    prompt = build_prompt(build_newspaper_request(shot))
    return prompt.replace(
        "react with curiosity followed by mild surprise or concern",
        shot.reaction,
    )
