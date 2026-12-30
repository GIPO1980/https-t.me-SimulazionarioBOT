"""BUSINESS — valutazione trasparente delle 24 evidenze M15.

Non introduce pesi direzionali arbitrari: applica soltanto il decadimento
temporale approvato (0.96**n), aggrega indicatori correlati in gruppi e
mantiene separati punteggio direzionale e contesto. Non calcola probabilità.
"""
from __future__ import annotations

from collections import defaultdict
from collections.abc import Mapping
from math import isfinite
from typing import Any

TEMPORAL_DECAY = 0.96

CONTEXTUAL_SIGNALS = (
    "ultima_quotazione", "massimi_recenti", "minimi_recenti", "atr_volatilita",
)
DIRECTIONAL_SIGNALS = (
    "variazione_recente", "ema_3_7", "ema_20", "ema_50", "ema_200",
    "distanza_prezzo_ema", "pendenza_ema", "macd", "istogramma_macd",
    "rsi", "divergenza_rsi", "volume_recente", "volume_relativo", "obv",
    "vwap", "supporti", "resistenze", "trend_line", "gap", "opening_range",
)
ALL_SIGNALS = CONTEXTUAL_SIGNALS + DIRECTIONAL_SIGNALS

DEFAULT_CORRELATION_GROUPS = {
    "ema_3_7": "struttura_ema",
    "distanza_prezzo_ema": "struttura_ema",
    "pendenza_ema": "struttura_ema",
    "ema_20": "medie_lente",
    "ema_50": "medie_lente",
    "ema_200": "medie_lente",
    "macd": "momentum_macd",
    "istogramma_macd": "momentum_macd",
    "volume_recente": "conferma_volumi",
    "volume_relativo": "conferma_volumi",
    "obv": "conferma_volumi",
    "supporti": "livelli_prezzo",
    "resistenze": "livelli_prezzo",
}
SIGNAL_LABELS = {
    "ultima_quotazione": "Ultima quotazione",
    "variazione_recente": "Variazione recente",
    "massimi_recenti": "Massimi recenti",
    "minimi_recenti": "Minimi recenti",
    "ema_3_7": "EMA 3/7",
    "ema_20": "EMA 20",
    "ema_50": "EMA 50",
    "ema_200": "EMA 200",
    "distanza_prezzo_ema": "Distanza prezzo-EMA",
    "pendenza_ema": "Pendenza EMA",
    "macd": "MACD",
    "istogramma_macd": "Istogramma MACD",
    "rsi": "RSI",
    "divergenza_rsi": "Divergenza RSI",
    "volume_recente": "Volume recente",
    "volume_relativo": "Volume relativo",
    "obv": "OBV",
    "vwap": "VWAP",
    "supporti": "Supporti",
    "resistenze": "Resistenze",
    "trend_line": "Trend line",
    "gap": "Gap",
    "opening_range": "Opening Range",
    "atr_volatilita": "ATR e volatilità",
}


def weight_for_distance(n: int) -> float:
    if isinstance(n, bool) or not isinstance(n, int) or n < 0:
        raise ValueError("age_bars deve essere un intero >= 0")
    return TEMPORAL_DECAY ** n


def temporal_signal(value: float, n: int) -> float:
    return _score(value) * weight_for_distance(n)


def _score(value: Any) -> float:
    if isinstance(value, bool):
        raise ValueError("score booleano non ammesso")
    try:
        result = float(value)
    except (TypeError, ValueError) as exc:
        raise ValueError("score numerico richiesto in [-1, +1]") from exc
    if not isfinite(result) or not -1.0 <= result <= 1.0:
        raise ValueError("score deve essere finito e compreso tra -1 e +1")
    return result


def _normalise(evidence: Mapping[str, Any]) -> dict[str, dict[str, Any]]:
    if not isinstance(evidence, Mapping):
        raise TypeError("evidence deve essere un mapping")
    unknown = set(evidence) - set(ALL_SIGNALS)
    if unknown:
        raise ValueError("Segnali sconosciuti: " + ", ".join(sorted(unknown)))
    out: dict[str, dict[str, Any]] = {}
    seen_ids: set[str] = set()
    for name, raw in evidence.items():
        if raw is None:
            continue
        item = dict(raw) if isinstance(raw, Mapping) else {"score": raw}
        status = str(item.get("status", "confirmed")).strip().lower()
        if status in {"missing", "absent", "invalidated", "invalid", "none"}:
            continue
        age = item.get("age_bars", 0)
        if isinstance(age, bool) or not isinstance(age, int) or age < 0:
            raise ValueError(f"{name}: age_bars deve essere un intero >= 0")
        identity = item.get("evidence_id")
        if identity is not None:
            identity = str(identity)
            if identity in seen_ids:
                continue
            seen_ids.add(identity)
        out[name] = {
            "score": _score(item.get("score")),
            "age_bars": age,
            "time_weight": weight_for_distance(age),
            "status": status,
            "group": item.get("correlation_group",
                              DEFAULT_CORRELATION_GROUPS.get(name, name)),
            "evidence_id": identity,
            "raw": item.get("raw"),
        }
    return out


def _mean(values: list[float]) -> float | None:
    return sum(values) / len(values) if values else None


def score_pose(evidence: Mapping[str, Any]) -> dict[str, Any]:
    """Valuta evidenze già normalizzate dal motore RDX.

    Formato per segnale:
      {"score": -1..1, "age_bars": 0, "status": "confirmed",
       "evidence_id": "id-univoco", "correlation_group": "gruppo", "raw": dato}
    Un numero [-1,+1] semplice equivale a score corrente confermato.
    """
    observations = _normalise(evidence)
    groups: dict[str, list[tuple[str, dict[str, Any]]]] = defaultdict(list)
    contextual = []
    for name, item in observations.items():
        if name in CONTEXTUAL_SIGNALS:
            contextual.append((name, item))
        else:
            groups[str(item["group"])].append((name, item))

    group_details = []
    group_scores = []
    for group, members in groups.items():
        # La recenza pesa ogni osservazione; il gruppo correlato conta una volta.
        denominator = sum(item["time_weight"] for _, item in members)
        value = (sum(item["score"] * item["time_weight"]
                     for _, item in members) / denominator) if denominator else 0.0
        group_scores.append(value)
        group_details.append({
            "group": group,
            "score": value,
            "signals": [{
                "name": name, "label": SIGNAL_LABELS[name],
                "score": item["score"], "age_bars": item["age_bars"],
                "temporal_weight": item["time_weight"],
                "status": item["status"], "raw": item["raw"],
            } for name, item in members],
        })

    contextual_scores = [
        item["score"] * item["time_weight"] for _, item in contextual
    ]
    directional_score = _mean(group_scores)
    contextual_score = _mean(contextual_scores)

    return {
        "directional_score": directional_score,
        "contextual_score": contextual_score,
        "directional_groups_available": len(group_scores),
        "contextual_signals_available": len(contextual),
        "signals_available": len(observations),
        "coverage": len(observations) / len(ALL_SIGNALS),
        "directional_groups": group_details,
        "contextual_details": [{
            "name": name, "label": SIGNAL_LABELS[name],
            "score": item["score"], "age_bars": item["age_bars"],
            "temporal_weight": item["time_weight"], "status": item["status"],
            "raw": item["raw"],
        } for name, item in contextual],
        "temporal_decay": TEMPORAL_DECAY,
        "composite_score": None,
        "is_probability": False,
        "classification": (
            "INSUFFICIENT_EVIDENCE" if not observations
            else "EVIDENCE_AVAILABLE_REQUIRES_TECHNICAL_INTERPRETATION"
        ),
    }


def rank_poses(pose_evidence: Mapping[str, Mapping[str, Any]]) -> list[dict[str, Any]]:
    """Ordina solo pose con punteggio direzionale disponibile; nessun mix arbitrario."""
    if not isinstance(pose_evidence, Mapping) or not pose_evidence:
        raise ValueError("pose_evidence deve contenere almeno una posa")
    ranked = []
    for pose, evidence in pose_evidence.items():
        if not isinstance(pose, str) or not pose.strip():
            raise ValueError("nome posa vuoto")
        result = score_pose(evidence)
        ranked.append({"pose": pose, **result})
    ranked.sort(
        key=lambda item: (
            item["directional_score"] is not None,
            item["directional_score"] if item["directional_score"] is not None else -2,
            item["coverage"],
        ),
        reverse=True,
    )
    return ranked


def validate() -> dict[str, Any]:
    assert len(ALL_SIGNALS) == 24
    assert len(DIRECTIONAL_SIGNALS) == 20
    assert len(CONTEXTUAL_SIGNALS) == 4
    assert weight_for_distance(0) == 1.0
    assert abs(weight_for_distance(1) - 0.96) < 1e-12
    assert abs(weight_for_distance(2) - 0.9216) < 1e-12
    return {"ok": True, "signals": 24, "directional": 20,
            "contextual": 4, "temporal_decay": TEMPORAL_DECAY}


if __name__ == "__main__":
    print(validate())
