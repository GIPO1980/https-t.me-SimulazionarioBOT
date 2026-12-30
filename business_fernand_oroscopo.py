"""BUSINESS — catalogo delle 12 configurazioni di Fernan Dalio.

Questo modulo associa una configurazione già determinata a una posa originale.
Non interpreta indicatori, non assegna autonomamente un segno al mercato e non
scarica immagini. La selezione tecnica deve arrivare dall'adattatore RDX/scoring.
"""

from __future__ import annotations

from datetime import date
from typing import Any, Mapping

CONFIGURATIONS: dict[str, dict[str, Any]] = {
    "ariete": {
        "number": 1,
        "sign": "Ariete",
        "technical_setup": "Rottura rialzista confermata",
        "description": "Il prezzo supera una resistenza e la chiusura M15 conferma la rottura.",
    },
    "toro": {
        "number": 2,
        "sign": "Toro",
        "technical_setup": "Rottura ribassista confermata",
        "description": "Il prezzo rompe un supporto e la chiusura M15 conferma la pressione ribassista.",
    },
    "gemelli": {
        "number": 3,
        "sign": "Gemelli",
        "technical_setup": "Ritracciamento rialzista",
        "description": "Il movimento rialzista principale resta valido durante una correzione.",
    },
    "cancro": {
        "number": 4,
        "sign": "Cancro",
        "technical_setup": "Ritracciamento ribassista",
        "description": "Il movimento ribassista principale resta valido durante un recupero temporaneo.",
    },
    "leone": {
        "number": 5,
        "sign": "Leone",
        "technical_setup": "Inversione rialzista",
        "description": "La struttura mostra segnali coerenti di passaggio da pressione ribassista a rialzista.",
    },
    "vergine": {
        "number": 6,
        "sign": "Vergine",
        "technical_setup": "Inversione ribassista",
        "description": "La struttura mostra segnali coerenti di passaggio da pressione rialzista a ribassista.",
    },
    "bilancia": {
        "number": 7,
        "sign": "Bilancia",
        "technical_setup": "Accelerazione del trend",
        "description": "Il trend esistente aumenta ritmo e partecipazione, senza confondere accelerazione e inversione.",
    },
    "scorpione": {
        "number": 8,
        "sign": "Scorpione",
        "technical_setup": "Esaurimento del trend",
        "description": "La spinta del trend perde efficacia e compaiono segnali di esaurimento da confermare.",
    },
    "sagittario": {
        "number": 9,
        "sign": "Sagittario",
        "technical_setup": "Compressione in preparazione di una rottura",
        "description": "La volatilità si contrae e il prezzo si comprime; la direzione della futura rottura non è anticipata.",
    },
    "capricorno": {
        "number": 10,
        "sign": "Capricorno",
        "technical_setup": "Falsa rottura",
        "description": "Il prezzo supera un livello ma non mantiene la rottura in chiusura o rientra nella struttura.",
    },
    "acquario": {
        "number": 11,
        "sign": "Acquario",
        "technical_setup": "Consolidamento laterale",
        "description": "Il prezzo oscilla in un intervallo riconoscibile senza una direzione dominante confermata.",
    },
    "pesci": {
        "number": 12,
        "sign": "Pesci",
        "technical_setup": "Divergenza prezzo-indicatori",
        "description": "Prezzo e indicatori di momentum mostrano un comportamento divergente.",
    },
}

# La posa originale segue l'associazione inversa approvata:
# configurazione 1 -> posa 12, configurazione 12 -> posa 1.
POSE_NUMBER_BY_CONFIGURATION = {
    key: 13 - item["number"] for key, item in CONFIGURATIONS.items()
}

# Calendario zodiacale convenzionale, usato solo per il segno del giorno.
# Non determina mai la configurazione tecnica né la posa più sostenuta.
_ZODIAC_DATE_RANGES = (
    (1, 20, "acquario"), (2, 19, "pesci"), (3, 21, "ariete"),
    (4, 20, "toro"), (5, 21, "gemelli"), (6, 21, "cancro"),
    (7, 23, "leone"), (8, 23, "vergine"), (9, 23, "bilancia"),
    (10, 23, "scorpione"), (11, 22, "sagittario"), (12, 22, "capricorno"),
)


def _key(value: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise ValueError("Configurazione zodiacale non valida")
    key = value.strip().casefold()
    if key not in CONFIGURATIONS:
        raise KeyError(f"Configurazione BUSINESS sconosciuta: {value}")
    return key


def get_configuration(sign: str) -> dict[str, Any]:
    """Restituisce una copia della configurazione canonica."""
    key = _key(sign)
    return dict(CONFIGURATIONS[key])


def get_pose_number(sign: str) -> int:
    """Restituisce il numero della posa originale associata al segno."""
    return int(POSE_NUMBER_BY_CONFIGURATION[_key(sign)])


def get_daily_sign(day: date | None = None) -> str:
    """Segno zodiacale convenzionale della data; solo elemento narrativo."""
    day = day or date.today()
    if not isinstance(day, date):
        raise TypeError("day deve essere datetime.date")
    month_day = (day.month, day.day)
    for month, boundary, sign in _ZODIAC_DATE_RANGES:
        if month_day < (month, boundary):
            previous = _ZODIAC_DATE_RANGES[
                (_ZODIAC_DATE_RANGES.index((month, boundary, sign)) - 1) % 12
            ][2]
            return CONFIGURATIONS[previous]["sign"]
    return CONFIGURATIONS["capricorno"]["sign"]


def build_fernand_payload(
    configuration: str | None,
    scoring: Mapping[str, Any] | None = None,
    pose_assets: Mapping[int, str] | None = None,
) -> dict[str, Any]:
    """Prepara i dati editoriali per il PDF senza inventare posa o immagine.

    configuration deve essere stata selezionata dall'adattatore tecnico sulla
    base delle evidenze RDX. Se manca, restituisce esplicitamente non determinabile.
    pose_assets, se fornito, deve associare il numero posa al percorso asset originale.
    """
    if configuration is None:
        return {
            "status": "NOT_DETERMINABLE",
            "message": "Evidenze insufficienti o conflittuali: configurazione non determinabile.",
            "configuration": None,
            "pose_number": None,
            "pose_asset": None,
            "scoring": dict(scoring or {}),
            "entertainment_only": True,
        }

    key = _key(configuration)
    config = get_configuration(key)
    pose_number = get_pose_number(key)
    asset = None
    if pose_assets is not None:
        asset = pose_assets.get(pose_number)
        if not asset:
            raise FileNotFoundError(
                f"Asset originale Fernan mancante per la posa {pose_number}"
            )

    return {
        "status": "CONFIGURATION_SELECTED",
        "configuration_key": key,
        "configuration": config,
        "pose_number": pose_number,
        "pose_asset": asset,
        "scoring": dict(scoring or {}),
        "entertainment_only": True,
        "technical_disclaimer": (
            "La configurazione descrive evidenze tecniche osservate; "
            "non è una previsione né una probabilità di successo."
        ),
    }


def validate() -> dict[str, Any]:
    assert len(CONFIGURATIONS) == 12
    assert len(set(POSE_NUMBER_BY_CONFIGURATION.values())) == 12
    assert set(POSE_NUMBER_BY_CONFIGURATION.values()) == set(range(1, 13))
    assert get_pose_number("ariete") == 12
    assert get_pose_number("pesci") == 1
    assert get_daily_sign(date(2026, 12, 30)) == "Capricorno"
    return {
        "ok": True,
        "configurations": len(CONFIGURATIONS),
        "original_pose_numbers": sorted(POSE_NUMBER_BY_CONFIGURATION.values()),
        "daily_sign_is_separate_from_technical_selection": True,
    }


if __name__ == "__main__":
    print(validate())
