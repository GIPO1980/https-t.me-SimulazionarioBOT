"""End-to-end wiring test for the six fail-closed M15 stage adapters.

The canonical catalog passes. Without explicit identity evidence and a local
Market Fabric database, the pipeline stops at the identity gate before
provider, MEGA, or scanner side effects can occur.
"""
from __future__ import annotations

import json
from pathlib import Path

from m15_pipeline import build_default_pipeline, read_journal, STAGES


def test_integrated_pipeline_passes_catalog_then_blocks_without_identity_inputs(
    tmp_path, monkeypatch
):
    monkeypatch.setenv("HOME", str(tmp_path / "isolated-home"))
    monkeypatch.delenv("M15_IDENTITY_REPORT", raising=False)
    monkeypatch.delenv("M15_DATABASE", raising=False)
    monkeypatch.delenv("M15_PROVIDER_ADAPTER", raising=False)
    monkeypatch.delenv("M15_REMOTE_VERIFIED_MANIFEST", raising=False)
    monkeypatch.delenv("M15_STAGED_RUN_DIRECTORY", raising=False)
    monkeypatch.delenv("M15_STAGING_ROOT", raising=False)
    monkeypatch.delenv("M15_ALLOW_PROVIDER_DOWNLOAD", raising=False)
    monkeypatch.delenv("M15_ALLOW_MEGA_UPLOAD", raising=False)
    monkeypatch.delenv("M15_ACQUISITION_NOOP", raising=False)

    journal = tmp_path / "integrated-pipeline.jsonl"
    pipeline = build_default_pipeline(
        journal_path=journal,
        run_id="integrated-real-adapters",
        catalog_fingerprint="9" * 64,
        allow_market_acquisition=False,
    )
    result = pipeline.run()

    assert result["status"] == "BLOCKED"
    assert result["blocked_at"] == "IDENTITY_AND_M15_GATE"
    assert result["reason"] == "identity_report_and_database_paths_must_be_explicit"
    rows = read_journal(journal)
    assert len(rows) == 2
    assert rows[0]["stage"] == "CATALOG_RECONCILIATION"
    assert rows[0]["status"] == "PASS"
    assert rows[1]["stage"] == "IDENTITY_AND_M15_GATE"
    assert rows[1]["status"] == "BLOCKED"
    assert rows[0]["evidence"]["catalog"]["listing_count"] == 212
    assert not (tmp_path / "isolated-home" / "storage").exists()


def test_each_concrete_stage_adapter_executes_its_real_gate_and_fails_closed(
    tmp_path, monkeypatch
):
    from m15_pipeline_adapters import build_stage_handlers

    monkeypatch.setenv("HOME", str(tmp_path / "isolated-home"))
    monkeypatch.setenv("PATH", str(tmp_path / "empty-bin"))
    monkeypatch.delenv("M15_IDENTITY_REPORT", raising=False)
    monkeypatch.delenv("M15_DATABASE", raising=False)
    monkeypatch.delenv("M15_PROVIDER_ADAPTER", raising=False)
    monkeypatch.delenv("M15_REMOTE_VERIFIED_MANIFEST", raising=False)
    monkeypatch.delenv("M15_STAGED_RUN_DIRECTORY", raising=False)
    monkeypatch.delenv("M15_STAGING_ROOT", raising=False)
    monkeypatch.delenv("M15_ALLOW_PROVIDER_DOWNLOAD", raising=False)
    monkeypatch.delenv("M15_ALLOW_MEGA_UPLOAD", raising=False)
    monkeypatch.delenv("M15_ACQUISITION_NOOP", raising=False)

    handlers = build_stage_handlers()
    assert tuple(handlers) == STAGES
    results = {name: handler() for name, handler in handlers.items()}

    assert tuple(results) == STAGES
    assert results["CATALOG_RECONCILIATION"].status == "PASS"
    assert results["CATALOG_RECONCILIATION"].evidence["catalog"]["listing_count"] == 212
    assert results["IDENTITY_AND_M15_GATE"].status == "BLOCKED"
    assert results["IDENTITY_AND_M15_GATE"].reason == (
        "identity_report_and_database_paths_must_be_explicit"
    )
    assert results["MEGA_PREFLIGHT"].reason == "rclone_not_installed"
    assert results["M15_PROGRESSIVE_ACQUISITION"].reason == (
        "identity_report_and_database_paths_must_be_explicit"
    )
    assert results["ARCHIVE_AND_MANIFEST_VERIFICATION"].reason == (
        "staged_m15_run_directory_not_configured"
    )
    assert results["SCANNER_FIRST_CYCLE"].status == "BLOCKED"
    assert results["SCANNER_FIRST_CYCLE"].reason == (
        "scanner_manifest_ledger_and_identity_report_required"
    )
    assert results["SCANNER_FIRST_CYCLE"].evidence["cycle_executed"] is False
