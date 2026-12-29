"""Shared, provider-agnostic prompt engine for SIMULazionario character animation.

This module prepares consistent image-to-video instructions. It does not render video:
connect a compatible image-to-video provider in a separate adapter.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, Optional


CHARACTERS: Dict[str, dict] = {
    "GIPO": {
        "reference": "assets/characters/GIPO/Gipo (steam).jpeg",
        "index": "FTSE MIB",
        "market_role": "Presenta e interpreta il FTSE MIB; i dati finanziari sono sempre quelli reali.",
        "voice": "assets/characters/GIPO/COMBO_jolly.opus",
        "identity": "Preserve the exact face, hair, body, clothing and accessories in the supplied GIPO reference.",
    },
    "ERMAO_VONTRY": {
        "reference": "assets/characters/ERMAO_VONTRY/Screenshot_2026-11-28-05-53-09-79_40deb401b9ffe8e1df2f1cc5ba480b12.jpg",
        "index": "FTSE Italia Mid Cap",
        "market_role": "Presenta e interpreta il FTSE Italia Mid Cap; i dati finanziari sono sempre quelli reali.",
        "identity": "Preserve the exact approved ErMao Vontry design in the supplied reference.",
        "voice_note": "When speech audio is supplied, use ErMao's established Italian with recognizable Portuguese accent.",
    },
    "DONROPLI_IVO": {
        "reference": "assets/characters/DONROPLI_IVO/IMG_20261128_055355.jpg",
        "index": "S&P 500",
        "market_role": "Presenta e interpreta l'S&P 500. Mantieni lo slogan canonico «SONO IO QUELLO COL MERCATO PIÙ GROSSO!».",
        "identity": "Preserve the exact face, hair, body, clothing and accessories in the supplied IVO reference.",
    },
    "FERNAN_DALIO": {
        "reference": "assets/characters/FERNAN_DALIO/rayDalio.jpeg",
        "index": "Dow Jones",
        "market_role": "Presenta e interpreta il Dow Jones; dati e segnali restano quelli degli strumenti reali.",
        "reference_status": "PROVISIONAL_NOT_APPROVED_MASTER",
        "master_approved": False,
        "voice": "assets/characters/FERNAN_DALIO/COMBO_ODDDIOO.mp3",
        "identity": "Preserve Fernan's canonical design: completely bald central and upper scalp; abundant tousled spiky hair only at the sides; sturdy/normal body with pronounced belly, not excessively obese; same height as Elena and ErMao.",
    },
    "ELENA_ARUTTOB": {
        "reference": "assets/characters/ELENA_ARUTTOB/elena.jpeg",
        "index": "DAX 40",
        "market_role": "Presenta e interpreta il DAX 40; dati e segnali restano quelli degli strumenti reali.",
        "identity": "Preserve Elena's approved design and blonde hair.",
    },
    "STEFAN_INHO": {
        "reference": "assets/characters/STEFAN_INHO/inho.jpeg",
        "index": "Nasdaq Composite",
        "market_role": "Presenta e interpreta il Nasdaq Composite; dati e segnali restano quelli degli strumenti reali.",
        "voice": "assets/characters/STEFAN_INHO/COMBO_voce Stefan Inho.opus",
        "identity": "Preserve the exact face, hair, body, clothing and accessories in the supplied Stefan Inho reference.",
    },
    "GEORGE_COLOMBO": {
        "reference": "assets/characters/GEORGE_COLOMBO/colomboG.jpeg",
        "index": "EURO STOXX 50",
        "market_role": "Presenta e interpreta l'EURO STOXX 50; dati e segnali restano quelli degli strumenti reali.",
        "voice": "assets/characters/GEORGE_COLOMBO/COMBO_commenda.opus",
        "identity": "Preserve George's approved design; retain the beige raincoat and badge wherever they are visible in the reference.",
    },
    "LA_TRANFA_DI_SPADE": {
        "reference": "https://raw.githubusercontent.com/GIPO1980/TranfyLAPdance/b7b51038fc734487dd7dbda378110fc3c256f3ab/TRANFY.jpg",
        "reference_status": "CANONICAL_EXTERNAL_MASTER",
        "canonical_master_repo": "GIPO1980/TranfyLAPdance",
        "index": None,
        "market_role": "Personaggio trasversale alle classifiche rialzi/ribassi e alle reazioni UP/DOWN; non rappresenta un indice.",
        "identity": "Use only the canonical TRANFY.jpg master from TranfyLapDance. Preserve its exact face, design, proportions, clothing, palette and canonical props; never fall back to a different local image.",
        "voice_note": "Use only the character's own approved audio assets; never borrow another character's voice.",
    },
}

MOTIONS: Dict[str, dict] = {
    "MOV_IDLE": {
        "duration": 5,
        "action": "Subtle natural breathing, tiny shoulder movement, two gentle non-synchronized blinks and a slight eye movement. Return to the original neutral pose.",
    },
    "MOV_TALK": {
        "duration": 6,
        "action": "Small speech-like mouth movement, one or two natural head nods and a restrained explanatory hand gesture near the torso. Finish with relaxed mouth and neutral pose.",
    },
    "MOV_POINT": {
        "duration": 5,
        "action": "Shift gaze toward a chart off-camera to the character's right, raise one arm naturally and point once with the index finger, hold briefly, lower the arm and return gaze to camera.",
    },
    "MOV_READ_NEWSPAPER": {
        "duration": 4,
        "action": "Perform a compact newspaper-reading sequence: look down at the front page, lift and open the newspaper with both hands, scan the headline, turn one page naturally, react with curiosity followed by mild surprise or concern, fold the paper and lower it toward the table, then glance toward camera. Keep the newspaper visible and anatomically stable; do not generate legible invented text.",
    },
}


@dataclass
class AnimationRequest:
    character: str
    motion: str
    scene: str = "Stable studio background; preserve the supplied background."
    dialogue: Optional[str] = None
    duration_seconds: Optional[int] = None


def build_prompt(request: AnimationRequest) -> str:
    """Return a deterministic prompt for an image-to-video model."""
    character_key = request.character.upper()
    motion_key = request.motion.upper()
    if character_key not in CHARACTERS:
        raise ValueError(f"Unknown character: {request.character}")
    if motion_key not in MOTIONS:
        raise ValueError(f"Unknown motion: {request.motion}")

    character = CHARACTERS[character_key]
    if character.get("master_approved", True) is False:
        raise ValueError(
            f"{character_key} render blocked: approved master image is not archived; "
            "the available rayDalio.jpeg is provisional and must not be used as the visual master."
        )
    motion = MOTIONS[motion_key]
    duration = request.duration_seconds or motion["duration"]
    if not 1 <= duration <= 12:
        raise ValueError("duration_seconds must be between 1 and 12")

    lines = [
        f"CHARACTER: {character_key}",
        f"REFERENCE IMAGE: {character['reference']}",
        f"IDENTITY LOCK: {character['identity']}",
        f"MARKET ROLE: {character.get('market_role', 'Ruolo narrativo trasversale.')}",
        f"SCENE: {request.scene}",
        f"ACTION ({duration} seconds): {motion['action']}",
        "CAMERA: locked-off camera; no zoom, pan or cuts unless explicitly requested.",
        "CONTINUITY: preserve face, identity, age appearance, body proportions, hairstyle, clothes, accessories, lighting and background across every frame.",
        "ANATOMY: natural body mechanics; no extra or fused fingers, duplicated limbs, face morphing, flicker or clothing changes.",
        "MOTION QUALITY: restrained, smooth acceleration and deceleration; keep uninvolved body parts still.",
        "END FRAME: settle into a clean neutral pose suitable for a direct edit to the next shot.",
    ]
    if request.dialogue:
        lines.extend([
            f"DIALOGUE: {request.dialogue}",
            "LIP SYNC: animate the mouth to the supplied dialogue audio only; do not invent speech or move the mouth of a silent listener.",
        ])
        if character.get("voice_note"):
            lines.append(character["voice_note"])
        if character.get("voice"):
            lines.append(f"CHARACTER VOICE REFERENCE FILE: {character['voice']}")
    else:
        lines.append("AUDIO: no generated speech; keep the shot silent for later sound design.")
    return "\n".join(lines)


def available_characters() -> list[str]:
    return list(CHARACTERS)


def available_motions() -> list[str]:
    return list(MOTIONS)


if __name__ == "__main__":
    # Example: python -m assets.animation.engine
    print(build_prompt(AnimationRequest("ELENA_ARUTTOB", "MOV_IDLE")))
