#!/usr/bin/env python3
"""Locate and fingerprint the original 169-listing M15 preflight artifacts.

Read-only: does not rerun preflight, fetch market data, modify the database,
copy files, upload to MEGA, change Git, or deploy anything.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any

EXPECTED_LISTINGS = 169
EXPECTED_MATRIX_ROWS = 2535
HOME = Path.home()
REPO_CANDIDATES = [
    HOME / "simulazionario-top149",
    HOME / "simulazionario-sync" / "simulazionario-bot",
    HOME / "storage" / "shared" / "Documents" / "SIMULazionario",
]
REPORT_NAME = "FINAL_PREFLIGHT_GATE.json"
IDENTITY_RELATIVE = Path("identity") / "identity_m15_results.json"


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def read_json(path: Path) -> Any:
    with path.open("r", encoding="utf-8") as stream:
        return json.load(stream)


def listing_rows(payload: Any) -> list[dict[str, Any]] | None:
    if isinstance(payload, list) and all(isinstance(x, dict) for x in payload):
        return payload
    if isinstance(payload, dict):
        for key in ("results", "records", "items", "listings", "instruments", "identity_results"):
            value = payload.get(key)
            if isinstance(value, list) and all(isinstance(x, dict) for x in value):
                return value
    return None


def summarize(path: Path) -> dict[str, Any]:
    gate = read_json(path)
    identity_path = path.parent / IDENTITY_RELATIVE
    if not identity_path.is_file():
        raise ValueError(f"identity_report_missing:{identity_path}")
    identity = read_json(identity_path)
    rows = listing_rows(identity)
    if rows is None:
        raise ValueError("identity_report_has_no_recognized_record_array")

    status_counts: dict[str, int] = {}
    tickers: list[str] = []
    for row in rows:
        status = str(row.get("status", "MISSING"))
        status_counts[status] = status_counts.get(status, 0) + 1
        ticker = row.get("ticker")
        if ticker is not None:
            tickers.append(str(ticker))

    unique_tickers = len(set(tickers))
    duplicates = sorted({x for x in tickers if tickers.count(x) > 1})
    probes = [probe for row in rows for probe in (row.get("probes") or []) if isinstance(probe, dict)]
    probe_sources = sorted({str(p.get("source_id")) for p in probes if p.get("source_id")})
    gate_keys = sorted(gate.keys()) if isinstance(gate, dict) else []
    identity_keys = sorted(identity.keys()) if isinstance(identity, dict) else []

    # Surface known gate fields without assuming absent fields are successful.
    gate_fields = {}
    if isinstance(gate, dict):
        for key in (
            "result", "runner_executed", "historical_download_started",
            "mega_upload_started", "render_deploy_started", "git_head",
            "baseline_sha256", "perimeter", "identity_report",
            "expected_listings", "identity_verified", "sdk_m15_verified",
            "quarantine", "download_authorized", "matrix",
            "matrix_rows", "matrix_integrity",
        ):
            if key in gate:
                gate_fields[key] = gate[key]

    return {
        "final_gate_path": str(path),
        "final_gate_sha256": sha256_file(path),
        "identity_report_path": str(identity_path),
        "identity_report_sha256": sha256_file(identity_path),
        "gate_keys": gate_keys,
        "gate_fields": gate_fields,
        "identity_top_level_keys": identity_keys,
        "identity_record_count": len(rows),
        "identity_status_counts": status_counts,
        "ticker_count": len(tickers),
        "unique_ticker_count": unique_tickers,
        "duplicate_tickers": duplicates,
        "first_record_keys": sorted(rows[0].keys()) if rows else [],
        "first_record_sample": rows[0] if rows else None,
        "probe_source_ids": probe_sources,
        "expected_listing_count": EXPECTED_LISTINGS,
        "expected_matrix_rows": EXPECTED_MATRIX_ROWS,
        "record_count_matches_expected": len(rows) == EXPECTED_LISTINGS,
        "manual_review_required": True,
        "catalog_import_performed": False,
        "database_modified": False,
        "market_data_acquired": False,
        "mega_upload_performed": False,
    }


def main() -> int:
    candidate_reports: set[Path] = set()
    searched_roots: list[str] = []
    for root in REPO_CANDIDATES:
        if not root.exists():
            continue
        searched_roots.append(str(root))
        reports = root / "reports"
        if reports.is_dir():
            candidate_reports.update(reports.glob("m15-preflight-only-*/" + REPORT_NAME))
            # Earlier preflight runs used reports/**/identity_m15_results.json.
            for identity in reports.glob("**/identity_m15_results.json"):
                candidate = identity.parent.parent / REPORT_NAME
                if candidate.is_file():
                    candidate_reports.add(candidate)

    candidates = sorted(p.resolve() for p in candidate_reports if p.is_file())
    if len(candidates) != 1:
        print(json.dumps({
            "status": "BLOCKED_AMBIGUOUS_SOURCE" if candidates else "SOURCE_NOT_FOUND",
            "searched_roots": searched_roots,
            "candidate_final_gate_reports": [str(p) for p in candidates],
            "candidate_count": len(candidates),
            "action": "No files changed. Resolve source uniqueness before catalog import.",
        }, ensure_ascii=False, indent=2))
        return 2

    try:
        result = summarize(candidates[0])
    except Exception as exc:
        print(json.dumps({
            "status": "BLOCKED_INVALID_SOURCE",
            "candidate_final_gate_report": str(candidates[0]),
            "error": str(exc),
            "action": "No files changed. Inspect the original preflight artifacts.",
        }, ensure_ascii=False, indent=2))
        return 2

    valid_count = result["record_count_matches_expected"]
    result["status"] = "SOURCE_FOUND_REQUIRES_GATE_REVIEW" if valid_count else "BLOCKED_LISTING_COUNT_MISMATCH"
    result["searched_roots"] = searched_roots
    print(json.dumps(result, ensure_ascii=False, indent=2, default=str))
    return 0 if valid_count else 2


if __name__ == "__main__":
    raise SystemExit(main())
