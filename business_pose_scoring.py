"""BUSINESS — scoring delle 24 evidenze M15 per le pose di Fernan Dalio.

Le evidenze devono essere già calcolate dal motore RDX su barre M15 chiuse.
Questo modulo non acquisisce dati, non calcola indicatori e non genera segnali.
Valori direzionali/contextual_score in ingresso: numeri normalizzati in [-1, +1].
"""

from __future__ import annotations

from collections import defaultdict
from collections.abc import Mapping, Sequence
from math import isfinite
from typing import Any

TEMPORAL_DECAY = 0.96
DIRECTIONAL_BUDGET = 0.65
CONTEXTUAL_BUDGET = 0.35

# Priorità relative concordate per i 20 segnali direzionali.
# La normalizzazione è automatica: la somma delle priorità è 89.5.
DIRECTIONAL_PRIORITIES = {
    "variazione_recente": 4.0,
    "ema_3_7": 16.0,
    "ema_20": 6.0,
    "ema_50": 5.0,
    "ema_200": 4.0,
    "distanza_prezzo_ema": 2.0,
    "pendenza_ema": 5.0,
    "macd": 4.0,
    "istogramma_macd": 3.0,
    "rsi": 2.0,
    "divergenza_rsi": 2.0,
    "volume_recente": 14.0,
    "volume_relativo": 12.0,
    "obv": 2.0,
    "vwap": 2.0,
    "supporti": 1.5,
    "resistenze": 1.5,
    "trend_line": 1.5,
    "gap": 1.0,
    "opening_range": 1.0,
}

CONTEXTUAL_SIGNALS = (
    "ultima_quotazione",
    "massimi_recenti",
    "minimi_recenti",
    "atr_volatilita",
)

ALL_SIGNALS = tuple(CONTEXTUAL_SIGNALS) + tuple(DIRECTIONAL_PRIORITIES)
DIRECTIONAL_PRIORITY_TOTAL = sum(DIRECTIONAL_PRIORITIES.values())

# Segnali che possono descrivere la stessa informazione sottostante.
# Il gruppo viene aggregato prima del punteggio: non si sommano due volte
# evidenze correlate. È possibile sovrascrivere il gruppo per singola evidenza.
DEFAULT_CORRELATION_GROUPS = {
    "ema_3_7": "struttura_ema",
    "distanza_prezzo_ema": "struttura_ema",
    "pendenza_ema": "struttura_ema",
    "ema_20": "struttura_ema_lenta",
    "ema_50": "struttura_ema_lenta",
    "ema_200": "struttura_ema_lenta",
    "macd": "momentum_macd",
    "istogramma_macd": "momentum_macd",
    "volume_recente": "conferma_volumi",
    "volume_relativo": "conferma_volumi",
    "obv": "conferma_volumi",
    "supporti": "livelli_prezzo",
    "resistenze": "livelli_prezzo",
}

_DEFAULT_GROUP_TOTALS: dict[str, float] = defaultdict(float)
for _signal, _priority in DIRECTIONAL_PRIORITIES.items():
    _group = DEFAULT_CORRELATION_GROUPS.get(_signal, _signal)
    _DEFAULT_GROUP_TOTALS[_group] = max(_DEFAULT_GROUP_TOTALS[_group], _priority)
DIRECTIONAL_EFFECTIVE_PRIORITY_TOTAL = sum(_DEFAULT_GROUP_TOTALS.values())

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
    """Peso relativo di un'evidenza n barre M15 chiuse fa."""
    if isinstance(n, bool) or not isinstance(n, int) or n < 0:
        raise ValueError("age_bars deve essere un intero >= 0")
    return TEMPORAL_DECAY ** n


def temporal_signal(value: float, n: int) -> float:
    """Applica il decadimento temporale senza alterare il valore grezzo."""
    return _finite_score(value) * weight_for_distance(n)


def _finite_score(value: Any) -> float:
    if isinstance(value, bool):
        raise ValueError("Il punteggio non può essere booleano")
    try:
        score = float(value)
    except (TypeError, ValueError) as exc:
        raise ValueError("Ogni evidenza deve contenere score numerico in [-1, 1]") from exc
    if not isfinite(score) or score < -1.0 or score > 1.0:
        raise ValueError("Ogni score deve essere finito e compreso tra -1 e +1")
    return score


def _normalise_observations(evidence: Mapping[str, Any]) -> dict[str, dict[str, Any]]:
    if not isinstance(evidence, Mapping):
        raise TypeError("evidence deve essere un mapping {nome_segnale: evidenza}")
    unknown = set(evidence) - set(ALL_SIGNALS)
    if unknown:
        raise ValueError("Segnali BUSINESS non riconosciuti: " + ", ".join(sorted(unknown)))

    observations: dict[str, dict[str, Any]] = {}
    seen_ids: set[str] = set()
    for name, raw in evidence.items():
        if raw is None:
            continue
        item = dict(raw) if isinstance(raw, Mapping) else {"score": raw}
        status = str(item.get("status", "confirmed")).strip().lower()
        if status in {"missing", "absent", "invalidated", "invalid", "none"}:
            continue
        score = _finite_score(item.get("score"))
        age = item.get("age_bars", 0)
        if isinstance(age, bool) or not isinstance(age, int) or age < 0:
            raise ValueError(f"{name}: age_bars deve essere un intero >= 0")
        evidence_id = item.get("evidence_id")
        if evidence_id is not None:
            evidence_id = str(evidence_id)
            if evidence_id in seen_ids:
                # La stessa osservazione non può essere conteggiata due volte.
                continue
            seen_ids.add(evidence_id)
        observations[name] = {
            "score": score,
            "age_bars": age,
            "time_weight": weight_for_distance(age),
            "status": status,
            "correlation_group": item.get(
                "correlation_group", DEFAULT_CORRELATION_GROUPS.get(name, name)
            ),
            "evidence_id": evidence_id,
            "raw": item.get("raw"),
        }
    return observations


def _aggregate_group(
    names: Sequence[str],
    observations: Mapping[str, Mapping[str, Any]],
    priorities: Mapping[str, float],
) -> tuple[float, float, list[dict[str, Any]]]:
    """Restituisce score, peso effettivo e dettaglio; un gruppo conta una volta."""
    numerator = 0.0
    denominator = 0.0
    details = []
    for name in names:
        obs = observations[name]
        base = float(priorities[name])
        temporal = float(obs["time_weight"])
        effective = base * temporal
        numerator += float(obs["score"]) * effective
        denominator += effective
        details.append({
            "signal": name,
            "label": SIGNAL_LABELS[name],
            "score": float(obs["score"]),
            "age_bars": int(obs["age_bars"]),
            "temporal_weight": temporal,
            "priority": base,
            "status": obs["status"],
        })
    if denominator <= 0:
        return 0.0, 0.0, details
    group_score = numerator / denominator
    # Cap di gruppo: il gruppo correlato pesa quanto il suo membro più forte,
    # non quanto la somma di tutti i membri.
    group_weight = max(float(priorities[n]) for n in names)
    newest = max(float(observations[n]["time_weight"]) for n in names)
    return group_score, group_weight * newest, details


def score_pose(evidence: Mapping[str, Any]) -> dict[str, Any]:
    """Valuta una posa sulle evidenze BUSINESS disponibili.

    Ogni valore può essere un float normalizzato [-1,+1] oppure:
      {"score": -1..1, "age_bars": 0, "status": "confirmed",
       "evidence_id": "...", "correlation_group": "...", "raw": ...}

    I segnali assenti/non validi vengono esclusi, mai convertiti in ribassisti.
    I segnali contestuali concorrono al contesto, non diventano voti direzionali.
    """
    obs = _normalise_observations(evidence)
    directional_groups: dict[str, list[str]] = defaultdict(list)
    contextual_names: list[str] = []

    for name, item in obs.items():
        if name in CONTEXTUAL_SIGNALS:
            contextual_names.append(name)
        else:
            directional_groups[str(item["correlation_group"])].append(name)

    dir_num = dir_den = 0.0
    directional_details = []
    for group, names in directional_groups.items():
        group_score, group_weight, details = _aggregate_group(
            names, obs, DIRECTIONAL_PRIORITIES
        )
        dir_num += group_score * group_weight
        dir_den += group_weight
        directional_details.append({
            "group": group,
            "score": group_score,
            "effective_weight": group_weight,
            "signals": details,
        })

    directional_score = dir_num / dir_den if dir_den else 0.0

    # I quattro segnali contestuali hanno pari peso all'interno del 35%.
    ctx_num = ctx_den = 0.0
    contextual_details = []
    for name in contextual_names:
        item = obs[name]
        weight = float(item["time_weight"])
        ctx_num += float(item["score"]) * weight
        ctx_den += weight
        contextual_details.append({
            "signal": name,
            "label": SIGNAL_LABELS[name],
            "score": float(item["score"]),
            "age_bars": int(item["age_bars"]),
            "temporal_weight": weight,
            "status": item["status"],
        })
    contextual_score = ctx_num / ctx_den if ctx_den else 0.0

    available_directional = len(obs) - len(contextual_names)
    directional_coverage = (
        min(1.0, dir_den / DIRECTIONAL_EFFECTIVE_PRIORITY_TOTAL)
        if dir_den else 0.0
    )
    contextual_coverage = len(contextual_names) / len(CONTEXTUAL_SIGNALS)
    coverage = (
        DIRECTIONAL_BUDGET * directional_coverage
        + CONTEXTUAL_BUDGET * contextual_coverage
    )

    # Se manca un intero comparto, non fingere che il comparto valga zero:
    # si rinormalizza sui soli comparti effettivamente disponibili.
    active_budget = (
        (DIRECTIONAL_BUDGET if dir_den else 0.0)
        + (CONTEXTUAL_BUDGET if ctx_den else 0.0)
    )
    if active_budget:
        signed_score = (
            (DIRECTIONAL_BUDGET * directional_score if dir_den else 0.0)
            + (CONTEXTUAL_BUDGET * contextual_score if ctx_den else 0.0)
        ) / active_budget
    else:
        signed_score = 0.0

    return {
        "signed_score": signed_score,
        "directional_score": directional_score,
        "contextual_score": contextual_score,
        "coverage": coverage,
        "directional_coverage": directional_coverage,
        "contextual_coverage": contextual_coverage,
        "available_signals": len(obs),
        "available_directional_signals": available_directional,
        "available_contextual_signals": len(contextual_names),
        "directional_priority_total": DIRECTIONAL_PRIORITY_TOTAL,
        "directional_effective_priority_total": DIRECTIONAL_EFFECTIVE_PRIORITY_TOTAL,
        "directional_groups": directional_details,
        "contextual_details": contextual_details,
        "temporal_decay": TEMPORAL_DECAY,
        "directional_budget": DIRECTIONAL_BUDGET,
        "contextual_budget": CONTEXTUAL_BUDGET,
        "classification": (
            "INSUFFICIENT_EVIDENCE" if not obs
            else "EVIDENCE_AVAILABLE_REQUIRES_INTERPRETATION"
        ),
        "is_probability": False,
    }


def rank_poses(pose_evidence: Mapping[str, Mapping[str, Any]]) -> list[dict[str, Any]]:
    """Ordina le pose usando le rispettive evidenze, senza inventare nomi/pose."""
    if not isinstance(pose_evidence, Mapping) or not pose_evidence:
        raise ValueError("pose_evidence deve contenere almeno una posa")
    ranked = []
    for pose_name, evidence in pose_evidence.items():
        if not isinstance(pose_name, str) or not pose_name.strip():
            raise ValueError("Ogni posa deve avere un nome non vuoto")
        result = score_pose(evidence)
        ranked.append({"pose": pose_name, **result})
    ranked.sort(
        key=lambda item: (
            item["coverage"] > 0,
            item["signed_score"],
            item["coverage"],
        ),
        reverse=True,
    )
    return ranked


def validate() -> dict[str, Any]:
    """Controllo strutturale rapido del catalogo BUSINESS."""
    assert len(ALL_SIGNALS) == 24
    assert len(DIRECTIONAL_PRIORITIES) == 20
    assert len(CONTEXTUAL_SIGNALS) == 4
    assert abs(weight_for_distance(0) - 1.0) < 1e-12
    assert abs(weight_for_distance(1) - 0.96) < 1e-12
    assert abs(weight_for_distance(2) - 0.9216) < 1e-12
    return {
        "ok": True,
        "signals": len(ALL_SIGNALS),
        "directional": len(DIRECTIONAL_PRIORITIES),
        "contextual": len(CONTEXTUAL_SIGNALS),
        "directional_priority_total": DIRECTIONAL_PRIORITY_TOTAL,
        "directional_effective_priority_total": DIRECTIONAL_EFFECTIVE_PRIORITY_TOTAL,
        "temporal_decay": TEMPORAL_DECAY,
    }


if __name__ == "__main__":
    print(validate())
