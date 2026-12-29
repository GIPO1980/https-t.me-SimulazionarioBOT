"""Turn structured scanner output into cautious Italian voice-over copy.

The adapter never invents a direction, price, confirmation, probability or target.
Only fields explicitly present in the scanner report may be spoken.
"""
from __future__ import annotations

from typing import Any, Mapping


def validate_scanner_report(report: Mapping[str, Any]) -> list[str]:
    errors: list[str] = []
    if not isinstance(report, Mapping):
        return ["Il report deve essere un oggetto/mapping."]
    if not report.get("ticker"):
        errors.append("ticker mancante")
    if not report.get("status"):
        errors.append("status mancante")
    if not report.get("as_of"):
        errors.append("as_of mancante")
    direction = str(report.get("direction", "")).upper()
    if direction and direction not in {"LONG", "SHORT", "NO_TRADE", "NEUTRAL"}:
        errors.append("direction deve essere LONG, SHORT, NO_TRADE o NEUTRAL")
    confirmations = report.get("confirmations", [])
    if confirmations is not None and not isinstance(confirmations, list):
        errors.append("confirmations deve essere una lista")
    missing = report.get("missing_confirmations", [])
    if missing is not None and not isinstance(missing, list):
        errors.append("missing_confirmations deve essere una lista")
    return errors


def _price(value: Any) -> str | None:
    if value is None or value == "":
        return None
    if isinstance(value, (int, float)):
        return f"{value:.3f}".replace(".", ",")
    return str(value)


def build_scanner_voiceover(report: Mapping[str, Any], character: str = "GIPO") -> dict[str, Any]:
    """Return voice-over text plus an explicit certainty classification."""
    errors = validate_scanner_report(report)
    if errors:
        raise ValueError("Report scanner non valido: " + "; ".join(errors))

    ticker = str(report["ticker"]).upper()
    status = str(report["status"]).upper()
    direction = str(report.get("direction", "NO_TRADE")).upper()
    confirmed = [str(x) for x in (report.get("confirmations") or []) if x]
    missing = [str(x) for x in (report.get("missing_confirmations") or []) if x]
    evidence = report.get("evidence") or {}
    if not isinstance(evidence, Mapping):
        evidence = {}

    lines = [f"Occhi su {ticker}. Report aggiornato al {report['as_of']}."]
    certainty = "NON_CONFERMATO"

    if status in {"CONFIRMED", "CONFIRMED_BREAKOUT", "CONFIRMED_BREAKDOWN"} and direction in {"LONG", "SHORT"} and confirmed:
        certainty = "CONFERMATO"
        side = "rialzista" if direction == "LONG" else "ribassista"
        lines.append(f"Il quadro è {side}: il report registra conferme effettive.")
        lines.append("Conferme: " + "; ".join(confirmed) + ".")
    else:
        lines.append("Attenzione: al momento non c'è un segnale direzionale sufficientemente confermato.")
        if direction in {"LONG", "SHORT"}:
            lines.append("L'ipotesi osservata è " + ("rialzista" if direction == "LONG" else "ribassista") + ", ma non va trattata come segnale operativo.")
        if missing:
            lines.append("Mancano queste conferme: " + "; ".join(missing) + ".")

    levels = report.get("levels") or {}
    if isinstance(levels, Mapping):
        for key, label in (("entry", "Ingresso indicativo"), ("invalidation", "Invalidazione"), ("stop", "Stop"), ("target_1", "Primo obiettivo"), ("target_2", "Secondo obiettivo")):
            value = _price(levels.get(key))
            if value is not None:
                lines.append(f"{label}: {value}.")

    volume = evidence.get("volume")
    if volume:
        lines.append(f"Volumi: {volume}.")
    timeframe = evidence.get("timeframes")
    if timeframe:
        lines.append(f"Timeframe: {timeframe}.")
    risk = report.get("risk_note")
    if risk:
        lines.append(f"Rischio da ricordare: {risk}.")

    # Running editorial gag: ErMao delivers the NO TRADE verdict.
    if direction == "NO_TRADE" and character.upper() == "ERMAO_VONTRY":
        lines.append('ErMao: "Zero tituli!"')

    lines.append("Questa è una lettura tecnica del report, non una certezza sul movimento futuro.")
    return {
        "character": character.upper(),
        "ticker": ticker,
        "direction": direction,
        "certainty": certainty,
        "as_of": str(report["as_of"]),
        "text": " ".join(lines),
        "used_confirmations": confirmed,
        "missing_confirmations": missing,
        "audio_policy": "GENERATE_ONLY_FROM_THIS_TEXT",
    }
