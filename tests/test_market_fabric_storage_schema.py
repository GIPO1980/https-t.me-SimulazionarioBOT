from __future__ import annotations

import sqlite3

import pytest

from market_fabric_v2.storage_schema import (
    SCHEMA_VERSION,
    initialize_database,
    verify_database,
)


def test_schema_initializes_and_verifies(tmp_path):
    path = tmp_path / "market_fabric.sqlite3"
    created = initialize_database(path, installed_at="2026-12-12T10:00:00+00:00")
    verified = verify_database(path)

    assert created["schema_version"] == SCHEMA_VERSION
    assert "benchmark_assignments" in created["tables"]
    assert "index_memberships" in created["tables"]
    assert "issuer_sector_tags" in created["tables"]
    assert "instrument_aliases" in created["tables"]
    assert "identity_quarantine" in created["tables"]
    assert "scanner_opportunities" in created["tables"]
    assert "reference_results" in created["tables"]
    assert "scanner_adjudications" in created["tables"]
    assert "feature_catalogue" in created["tables"]
    assert "context_snapshots" in created["tables"]
    assert "scanner_events" in created["tables"]
    assert "scanner_outcomes" in created["tables"]
    assert verified["valid"] is True
    assert verified["integrity_check"] == "ok"


def test_initialization_is_idempotent_and_does_not_replace_schema_meta(tmp_path):
    path = tmp_path / "market_fabric.sqlite3"
    initialize_database(path, installed_at="2026-12-12T10:00:00+00:00")
    initialize_database(path, installed_at="2026-12-13T10:00:00+00:00")

    connection = sqlite3.connect(path)
    try:
        rows = connection.execute(
            "SELECT schema_version, installed_at FROM schema_meta"
        ).fetchall()
    finally:
        connection.close()

    assert rows == [(SCHEMA_VERSION, "2026-12-12T10:00:00+00:00")]


def test_catalog_and_evidence_rows_are_append_only(tmp_path):
    path = tmp_path / "market_fabric.sqlite3"
    initialize_database(path, installed_at="2026-12-12T10:00:00+00:00")
    connection = sqlite3.connect(path)
    try:
        connection.execute(
            "INSERT INTO issuers(issuer_id, issuer_name, source_name, recorded_at) "
            "VALUES ('ISSUER-1', 'Example issuer', 'fixture', '2026-12-12T10:00:00Z')"
        )
        connection.commit()

        with pytest.raises(sqlite3.IntegrityError, match="append_only"):
            connection.execute(
                "UPDATE issuers SET issuer_name='Changed' WHERE issuer_id='ISSUER-1'"
            )
        connection.rollback()

        with pytest.raises(sqlite3.IntegrityError, match="append_only"):
            connection.execute("DELETE FROM issuers WHERE issuer_id='ISSUER-1'")
        connection.rollback()
    finally:
        connection.close()


def test_schema_rejects_unsupported_asset_classes(tmp_path):
    path = tmp_path / "market_fabric.sqlite3"
    initialize_database(path, installed_at="2026-12-12T10:00:00+00:00")
    connection = sqlite3.connect(path)
    try:
        with pytest.raises(sqlite3.IntegrityError):
            connection.execute(
                "INSERT INTO instruments(instrument_id, instrument_name, asset_class, "
                "source_name, quality_status, recorded_at) "
                "VALUES ('I-1', 'Example', 'CRYPTO', 'fixture', 'VERIFIED', '2026-12-12T10:00:00Z')"
            )
    finally:
        connection.close()
