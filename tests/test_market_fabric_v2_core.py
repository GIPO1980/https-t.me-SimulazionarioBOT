import json

import pytest

from market_fabric_v2.core import (
    Instrument,
    build_scannertab,
    instrument_identity,
    make_record,
    outcome_statistics,
    validate_catalog,
    write_immutable_manifest,
    write_immutable_part,
)


def sample_instrument(**overrides):
    values = dict(
        instrument_id="it-1",
        ticker="AAA",
        name="Example S.p.A.",
        asset_class="EQUITY",
        mic="XMIL",
        currency="EUR",
        source_name="official-exchange",
        source_url="https://example.invalid/list",
        memberships=("ITALY_LIST_1",),
        isin="IT0000000001",
        listing_id="XMIL-ORD",
        verified_at="2026-12-09T12:00:00Z",
    )
    values.update(overrides)
    return Instrument(**values)


def test_catalog_validates_listing_identity_and_scope():
    result = validate_catalog([sample_instrument()])
    assert result["valid"] is True
    assert result["instrument_count"] == 1
    assert result["membership_counts"] == {"ITALY_LIST_1": 1}


def test_catalog_rejects_duplicate_listing_identity():
    result = validate_catalog([
        sample_instrument(instrument_id="one"),
        sample_instrument(instrument_id="two"),
    ])
    assert result["valid"] is False
    assert any("duplicate listing identity" in item for item in result["errors"])


def test_distinct_mic_keeps_listing_identity_separate():
    first = sample_instrument()
    second = sample_instrument(instrument_id="it-2", mic="XETR", listing_id="XETR-ORD")
    assert instrument_identity(first) != instrument_identity(second)


def test_commodity_requires_actual_future_contract():
    commodity = sample_instrument(
        asset_class="COMMODITY_FUTURE",
        memberships=("COMMODITY",),
        isin=None,
        listing_id="NYMEX-NG-F27",
        metadata={"underlying_contract": "NGF27"},
    )
    with pytest.raises(ValueError, match="contract expiry"):
        commodity.validate()


def test_vorvel_underlying_fails_closed_for_wrong_issuer():
    underlying = sample_instrument(
        asset_class="FIXED_LEVERAGE_UNDERLYING",
        memberships=("FINECO_VORVEL_FIXLEV_DAX_ADR",),
        metadata={
            "issuer": "OtherBank",
            "product_family": "VORVEL",
            "leverage_type": "FIXLEV",
            "certificate_isin": "IT0000000002",
        },
    )
    with pytest.raises(ValueError, match="FinecoBank"):
        underlying.validate()


def test_outcome_rates_have_explicit_matured_denominator():
    result = outcome_statistics([
        {"outcome_status": "SUCCESS"},
        {"outcome_status": "FAILURE"},
        {"outcome_status": "UNRESOLVED"},
        {"outcome_status": "PENDING"},
    ])
    assert result["matured_denominator"] == 2
    assert result["success_rate_pct"] == 50.0
    assert result["failure_rate_pct"] == 50.0
    assert result["unresolved_excluded_from_denominator"] == 1


def test_scannertab_excludes_unverified_and_future_records():
    records = [
        make_record("FEATURE", "it-1", {"rsi": 55}, "test",
                    valid_time="2026-12-09T10:00:00Z"),
        make_record("FEATURE", "it-1", {"rsi": 99}, "test",
                    quality_status="UNAVAILABLE",
                    valid_time="2026-12-09T10:00:00Z"),
        make_record("FEATURE", "it-2", {"rsi": 70}, "test",
                    valid_time="2026-12-10T10:00:00Z"),
    ]
    view = build_scannertab(records, "2026-12-09T12:00:00Z")
    assert view["record_count"] == 1
    assert view["records"][0]["instrument_id"] == "it-1"


def test_immutable_part_and_manifest_refuse_overwrite(tmp_path):
    part = tmp_path / "part-001.jsonl"
    record = make_record("EVENT", None, {"event": "sample"}, "test")
    metadata = write_immutable_part(part, [record])
    assert metadata["record_count"] == 1
    assert metadata["sha256"]
    with pytest.raises(FileExistsError):
        write_immutable_part(part, [record])

    manifest = tmp_path / "manifest-001.json"
    manifest_hash = write_immutable_manifest(manifest, {"parts": [metadata]})
    assert manifest_hash
    parsed = json.loads(manifest.read_text())
    assert parsed["parts"][0]["sha256"] == metadata["sha256"]
    with pytest.raises(FileExistsError):
        write_immutable_manifest(manifest, {"parts": []})
