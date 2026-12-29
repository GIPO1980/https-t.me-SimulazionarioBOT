from __future__ import annotations

import csv
import pytest

from m15_catalog_reconciliation import (
    CatalogReconciliationError, EXPECTED_LOTS, REQUIRED_COLUMNS, reconcile_catalog,
)


def write_catalog(path, rows):
    fields = sorted(REQUIRED_COLUMNS | {"source_sha256"})
    with path.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)


def valid_rows():
    rows = []
    for lot, count in EXPECTED_LOTS.items():
        for index in range(count):
            rows.append({
                "perimeter_id": "CANONICAL_214",
                "perimeter_lot": lot,
                "listing_id": f"{lot}|listing-{index}",
                "identity_key": f"{lot}|identity-{index}",
                "ticker": f"T{index}",
                "market": "TEST",
                "source_mapping_status": "CANDIDATE_NOT_VERIFIED",
                "identity_status": "PENDING_IDENTITY_VERIFICATION",
                "m15_status": "NOT_REVALIDATED_IN_CANONICAL_214",
                "source_sha256": "a" * 64 if lot == "BASE169" else "",
            })
    return rows


def test_reconcile_canonical_214_reports_identity_and_m15_separately(tmp_path):
    path = tmp_path / "catalog.csv"
    write_catalog(path, valid_rows())
    result = reconcile_catalog(path)
    assert result["status"] == "PASS"
    assert result["listing_count"] == 214
    assert result["lot_counts"] == EXPECTED_LOTS
    assert result["identity_certification_performed"] is False
    assert result["m15_bar_availability_verified"] is False


def test_reconcile_rejects_duplicate_listing_id(tmp_path):
    rows = valid_rows()
    rows[-1]["listing_id"] = rows[0]["listing_id"]
    path = tmp_path / "catalog.csv"
    write_catalog(path, rows)
    with pytest.raises(CatalogReconciliationError, match="duplicate_listing_id"):
        reconcile_catalog(path)


def test_reconcile_rejects_wrong_lot_counts(tmp_path):
    path = tmp_path / "catalog.csv"
    write_catalog(path, valid_rows()[:-1])
    with pytest.raises(CatalogReconciliationError, match="canonical_catalog_count"):
        reconcile_catalog(path)


def test_reconcile_rejects_conflicting_base_source_hashes(tmp_path):
    rows = valid_rows()
    rows[0]["source_sha256"] = "b" * 64
    path = tmp_path / "catalog.csv"
    write_catalog(path, rows)
    with pytest.raises(CatalogReconciliationError, match="base169_source_fingerprint"):
        reconcile_catalog(path)
