"""Market Fabric v2: deterministic core primitives.

This module deliberately has no provider, network, Telegram, or MEGA side effects.
Provider adapters and remote publication are separate, explicitly gated layers.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from hashlib import sha256
import json
from pathlib import Path
from typing import Any, Iterable, Mapping, Sequence

SCHEMA_VERSION = "2.0"
ALLOWED_ASSET_CLASSES = {
    "INDEX", "VOLATILITY_INDEX", "COMMODITY_FUTURE", "EQUITY",
    "ADR", "FIXED_LEVERAGE_UNDERLYING",
}
ALLOWED_QUALITY = {
    "VERIFIED", "PARTIAL", "STALE", "UNAVAILABLE", "INVALID", "CONFLICTED",
}
REQUIRED_UNIVERSES = {
    "INDEX", "VIX", "COMMODITY", "ITALY_LIST_1", "ITALY_LIST_2",
    "NASDAQ_ALL", "SP500", "DOW_SELECTED", "FINECO_VORVEL_FIXLEV_DAX_ADR",
}


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


def canonical_json(value: Any) -> str:
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def digest_bytes(data: bytes) -> str:
    return sha256(data).hexdigest()


def digest_file(path: Path) -> str:
    h = sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


@dataclass(frozen=True)
class Instrument:
    instrument_id: str
    ticker: str
    name: str
    asset_class: str
    mic: str
    currency: str
    source_name: str
    source_url: str
    memberships: tuple[str, ...]
    isin: str | None = None
    listing_id: str | None = None
    provider_symbol: str | None = None
    active: bool = True
    valid_from: str | None = None
    valid_to: str | None = None
    verified_at: str | None = None
    related_instrument_ids: tuple[str, ...] = ()
    metadata: Mapping[str, Any] = field(default_factory=dict)

    def validate(self) -> None:
        for key in ("instrument_id", "ticker", "name", "asset_class", "mic",
                    "currency", "source_name", "source_url"):
            if not getattr(self, key):
                raise ValueError(f"instrument field required: {key}")
        if self.asset_class not in ALLOWED_ASSET_CLASSES:
            raise ValueError(f"unsupported asset_class: {self.asset_class}")
        if not self.memberships:
            raise ValueError("at least one sourced universe membership is required")
        if self.asset_class == "VOLATILITY_INDEX" and "VIX" not in self.memberships:
            raise ValueError("volatility index must be explicitly classified as VIX")
        if self.asset_class == "COMMODITY_FUTURE":
            if not self.metadata.get("underlying_contract"):
                raise ValueError("commodity future requires the actual underlying contract")
            if not self.metadata.get("contract_expiry"):
                raise ValueError("commodity future requires contract expiry")
        if self.asset_class == "FIXED_LEVERAGE_UNDERLYING":
            if self.metadata.get("issuer") != "FinecoBank":
                raise ValueError("only FinecoBank-issued VORVEL FIXLEV underlyings are in scope")
            if self.metadata.get("product_family") != "VORVEL":
                raise ValueError("underlying must be linked to VORVEL")
            if self.metadata.get("leverage_type") != "FIXLEV":
                raise ValueError("underlying must be linked to fixed leverage")
            if not self.metadata.get("certificate_isin"):
                raise ValueError("certificate ISIN is required for traceability")
        if self.asset_class == "ADR" and not self.related_instrument_ids:
            raise ValueError("ADR must explicitly link its related underlying/listing")
        for membership in self.memberships:
            if membership not in REQUIRED_UNIVERSES:
                raise ValueError(f"membership outside approved perimeter: {membership}")


def instrument_identity(instrument: Instrument) -> str:
    """Listing-level identity; issuer/security identity alone never merges listings."""
    if instrument.isin:
        return f"ISIN:{instrument.isin.upper()}|MIC:{instrument.mic.upper()}|LISTING:{instrument.listing_id or ''}"
    if instrument.provider_symbol:
        return f"PROVIDER:{instrument.source_name}|ID:{instrument.provider_symbol}|MIC:{instrument.mic.upper()}"
    return f"TICKER:{instrument.ticker.upper()}|MIC:{instrument.mic.upper()}|CLASS:{instrument.asset_class}"


def validate_catalog(instruments: Sequence[Instrument]) -> dict[str, Any]:
    by_id: dict[str, Instrument] = {}
    by_identity: dict[str, str] = {}
    membership_counts: dict[str, int] = {}
    errors: list[str] = []
    for instrument in instruments:
        try:
            instrument.validate()
        except ValueError as exc:
            errors.append(f"{instrument.instrument_id}: {exc}")
            continue
        if instrument.instrument_id in by_id:
            errors.append(f"duplicate instrument_id: {instrument.instrument_id}")
            continue
        identity = instrument_identity(instrument)
        if identity in by_identity:
            errors.append(
                f"duplicate listing identity {identity}: "
                f"{by_identity[identity]} and {instrument.instrument_id}"
            )
            continue
        by_id[instrument.instrument_id] = instrument
        by_identity[identity] = instrument.instrument_id
        for membership in instrument.memberships:
            membership_counts[membership] = membership_counts.get(membership, 0) + 1
    return {
        "valid": not errors,
        "instrument_count": len(by_id),
        "membership_counts": dict(sorted(membership_counts.items())),
        "missing_universes": sorted(REQUIRED_UNIVERSES - set(membership_counts)),
        "errors": errors,
    }


def _record_id(record: Mapping[str, Any]) -> str:
    body = {k: v for k, v in record.items() if k not in {"record_id", "ingested_at"}}
    return digest_bytes(canonical_json(body).encode("utf-8"))


def make_record(record_type: str, instrument_id: str | None, payload: Mapping[str, Any],
                source_name: str, source_url: str | None = None,
                valid_time: str | None = None, known_at: str | None = None,
                quality_status: str = "VERIFIED",
                algorithm_id: str | None = None,
                algorithm_version: str | None = None,
                input_record_ids: Sequence[str] = (),
                limitations: Sequence[str] = ()) -> dict[str, Any]:
    if quality_status not in ALLOWED_QUALITY:
        raise ValueError(f"invalid quality_status: {quality_status}")
    record = {
        "schema_version": SCHEMA_VERSION,
        "record_type": record_type,
        "instrument_id": instrument_id,
        "valid_time": valid_time,
        "known_at": known_at,
        "ingested_at": utc_now(),
        "source_name": source_name,
        "source_url": source_url,
        "quality_status": quality_status,
        "algorithm_id": algorithm_id,
        "algorithm_version": algorithm_version,
        "input_record_ids": list(input_record_ids),
        "payload": dict(payload),
        "limitations": list(limitations),
    }
    record["record_id"] = _record_id(record)
    return record


def write_immutable_part(path: str | Path, records: Iterable[Mapping[str, Any]]) -> dict[str, Any]:
    """Create one new JSONL part. Existing paths are rejected; never rewrite a part."""
    target = Path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    rows = list(records)
    if not rows:
        raise ValueError("refusing to publish an empty part")
    encoded = "".join(canonical_json(row) + "\n" for row in rows).encode("utf-8")
    with target.open("xb") as stream:
        stream.write(encoded)
        stream.flush()
    return {
        "path": str(target),
        "sha256": digest_bytes(encoded),
        "record_count": len(rows),
        "schema_version": SCHEMA_VERSION,
        "first_record_id": rows[0].get("record_id"),
        "last_record_id": rows[-1].get("record_id"),
    }


def write_immutable_manifest(path: str | Path, manifest: Mapping[str, Any]) -> str:
    target = Path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    body = dict(manifest)
    body.setdefault("schema_version", SCHEMA_VERSION)
    body.setdefault("created_at", utc_now())
    body["manifest_sha256"] = digest_bytes(canonical_json(body).encode("utf-8"))
    encoded = (canonical_json(body) + "\n").encode("utf-8")
    with target.open("xb") as stream:
        stream.write(encoded)
        stream.flush()
    return digest_bytes(encoded)


def outcome_statistics(outcomes: Iterable[Mapping[str, Any]]) -> dict[str, Any]:
    """Statistics use only matured, explicitly classified outcomes."""
    counts = {"SUCCESS": 0, "FAILURE": 0, "UNRESOLVED": 0, "PENDING": 0}
    for outcome in outcomes:
        status = str(outcome.get("outcome_status", "PENDING")).upper()
        if status not in counts:
            raise ValueError(f"unknown outcome_status: {status}")
        counts[status] += 1
    matured = counts["SUCCESS"] + counts["FAILURE"]
    return {
        **counts,
        "matured_denominator": matured,
        "success_rate_pct": round(100 * counts["SUCCESS"] / matured, 4) if matured else None,
        "failure_rate_pct": round(100 * counts["FAILURE"] / matured, 4) if matured else None,
        "unresolved_excluded_from_denominator": counts["UNRESOLVED"],
        "pending_excluded_from_denominator": counts["PENDING"],
    }


def build_scannertab(records: Iterable[Mapping[str, Any]], as_of: str) -> dict[str, Any]:
    """Build a transparent read model; it does not invent signals or outcomes."""
    rows = []
    for record in records:
        if record.get("quality_status") not in {"VERIFIED", "PARTIAL"}:
            continue
        if record.get("valid_time") and record["valid_time"] > as_of:
            continue
        rows.append({
            "record_id": record.get("record_id"),
            "instrument_id": record.get("instrument_id"),
            "record_type": record.get("record_type"),
            "valid_time": record.get("valid_time"),
            "known_at": record.get("known_at"),
            "quality_status": record.get("quality_status"),
            "payload": record.get("payload", {}),
            "source_name": record.get("source_name"),
            "source_url": record.get("source_url"),
            "algorithm_id": record.get("algorithm_id"),
            "algorithm_version": record.get("algorithm_version"),
        })
    rows.sort(key=lambda row: (row.get("instrument_id") or "", row.get("valid_time") or ""))
    return {
        "schema_version": SCHEMA_VERSION,
        "as_of": as_of,
        "record_count": len(rows),
        "records": rows,
        "limitations": ["Read model only: no trading signal is inferred by this function."],
    }
