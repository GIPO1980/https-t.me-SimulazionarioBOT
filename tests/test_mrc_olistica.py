import math
from datetime import datetime, timezone, timedelta

import pytest

from mrc_olistica import (
    MRCError, SCANNER_FAMILIES, append_graph_edges, append_learning_snapshot,
    append_observations, append_wae_features, build_learning_snapshot,
    build_sparse_tensor, ingest_scanner_events, make_scanner_observation,
    mrc_paths, read_verified, replay_point_in_time, replay_wae_universe, wae_analyze_ohlcv,
)


def event(scanner="FRATTALI", suffix="1"):
    return {
        "scanner_id": scanner,
        "listing_id": "AAA|XMIL",
        "instrument_id": "AAA",
        "timeframe": "15m",
        "bar_close_time": "2026-12-14T09:15:00Z",
        "known_at": "2026-12-14T09:15:00Z",
        "observed_at": "2026-12-14T09:15:00Z",
        "event_id": "event-" + suffix,
        "event_code": "GEOMETRY_CLUSTER",
        "direction": "LONG",
        "reference_close": 10.5,
        "details": {"dimension": 3, "similarity": 0.82},
        "data_manifest_sha256": "a" * 64,
        "scanner_version": "0.1",
    }


def test_registry_contains_all_eleven_scanner_families():
    assert len(SCANNER_FAMILIES) == 11
    assert {"CANDLE", "TREND", "LONG", "SHORT", "BANDS", "CLOUD",
            "GAP", "VOLUME", "FRATTALI", "FAKE", "MA_CROSS"} == set(SCANNER_FAMILIES)


def test_scanner_event_adapts_to_mrc_without_mutating_source():
    source = event()
    original = dict(source)
    row = make_scanner_observation("FRATTALI", source)
    assert source == original
    assert row["record_type"] == "OBSERVATION"
    assert row["source_record_id"] == "event-1"
    assert row["known_at"] == "2026-12-14T09:15:00Z"


def test_ingestion_is_append_only_idempotent_and_hash_verified(tmp_path):
    source = event()
    assert ingest_scanner_events(tmp_path, "FRATTALI", [source],
                                 recorded_at="2026-12-14T09:16:00Z") == 1
    assert ingest_scanner_events(tmp_path, "FRATTALI", [source],
                                 recorded_at="2026-12-14T09:16:00Z") == 0
    rows = read_verified(mrc_paths(tmp_path)["observations"])
    assert len(rows) == 1
    assert rows[0]["scanner_id"] == "FRATTALI"


def test_scanner_mismatch_and_missing_source_are_rejected():
    with pytest.raises(MRCError, match="scanner_partition_mismatch"):
        make_scanner_observation("CANDLE", event("FRATTALI"))
    bad = event()
    bad.pop("event_id")
    with pytest.raises(MRCError, match="source_event_id_required"):
        make_scanner_observation("FRATTALI", bad)


def test_sparse_tensor_keeps_absence_as_absence():
    rows = [
        make_scanner_observation("FRATTALI", event()),
        make_scanner_observation("GAP", event("GAP", "2")),
    ]
    tensor = build_sparse_tensor(rows)
    assert tensor["axis_order"] == [
        "listing_id", "valid_time", "timeframe", "scanner_id", "feature"
    ]
    assert tensor["observed_cells"] == 4
    assert tensor["missingness"] == "SPARSE_EXPLICIT; ABSENCE_IS_NOT_ZERO"
    assert "0" not in [str(cell["value"]) for cell in tensor["cells"]]


def test_graph_edges_require_explicit_lineage_and_are_immutable(tmp_path):
    edge = {
        "from_id": "LISTING:AAA|XMIL", "to_id": "SECTOR:INDUSTRIALS",
        "relation_type": "BELONGS_TO", "known_at": "2026-12-14T09:00:00Z",
        "source_record_id": "official-classification-1",
        "source_sha256": "b" * 64,
    }
    assert append_graph_edges(tmp_path, [edge]) == 1
    assert append_graph_edges(tmp_path, [edge]) == 0
    assert len(read_verified(mrc_paths(tmp_path)["graph_edges"])) == 1
    bad = dict(edge)
    bad.pop("source_record_id")
    with pytest.raises(MRCError, match="graph_edge_requires_source_and_known_at"):
        append_graph_edges(tmp_path, [bad])


def test_replay_excludes_observations_not_yet_known():
    early = make_scanner_observation("FRATTALI", event())
    later_source = event("GAP", "later")
    later_source["known_at"] = "2026-12-14T10:00:00Z"
    later = make_scanner_observation("GAP", later_source)
    rows = list(replay_point_in_time(
        [later, early], as_of="2026-12-14T09:30:00Z"
    ))
    assert [row["scanner_id"] for row in rows] == ["FRATTALI"]


def test_wae_uses_only_closed_uniform_bars_and_returns_descriptors():
    start = datetime(2026, 12, 1, tzinfo=timezone.utc)
    bars = []
    for i in range(64):
        close = 100.0 * math.exp(0.001 * math.sin(2 * math.pi * i / 12))
        bars.append({
            "bar_close_time": (start + timedelta(minutes=15 * i)).isoformat(),
            "close": close, "closed": True,
        })
    result = wae_analyze_ohlcv(
        bars, window=64, series_id="AAA|XMIL", timeframe="15m"
    )
    assert result["feature_family"] == "WAE"
    assert result["input_series_type"] == "LOG_RETURN"
    assert result["interpretation"] == "DESCRIPTIVE_ONLY"
    assert result["dominant_frequencies"]
    with pytest.raises(MRCError, match="wae_requires_closed_bars"):
        wae_analyze_ohlcv(
            bars[:-1] + [{**bars[-1], "closed": False}],
            window=64, series_id="AAA|XMIL", timeframe="15m"
        )


def test_wae_feature_ledger_is_idempotent(tmp_path):
    start = datetime(2026, 12, 1, tzinfo=timezone.utc)
    bars = [{
        "bar_close_time": (start + timedelta(minutes=15 * i)).isoformat(),
        "close": 100 + math.sin(i / 3), "closed": True,
    } for i in range(40)]
    feature = wae_analyze_ohlcv(
        bars, window=32, series_id="AAA|XMIL", timeframe="15m"
    )
    assert append_wae_features(tmp_path, [feature]) == 1
    assert append_wae_features(tmp_path, [feature]) == 0


def test_learning_is_directional_only_and_not_calibrated():
    rows = [{
        "record_type": "DIRECTIONAL_OUTCOME", "scanner_id": "CANDLE",
        "known_at": "2026-12-14T09:30:00Z", "status": "MATURED",
        "outcome_class": "CORRECT",
    }]
    snapshot = build_learning_snapshot(
        rows, known_before="2026-12-14T10:00:00Z"
    )
    assert snapshot["calibration_status"] == "NOT_CALIBRATED"
    assert snapshot["by_scanner"]["CANDLE"]["correct"] == 1
    assert snapshot["trade_simulation_outcomes_used"] is False
    with pytest.raises(MRCError, match="directional_outcome_only"):
        build_learning_snapshot(
            [{"record_type": "TRADE_SIMULATION_OUTCOME"}],
            known_before="2026-12-14T10:00:00Z"
        )


def test_learning_snapshot_append_is_idempotent(tmp_path):
    snapshot = build_learning_snapshot(
        [], known_before="2026-12-14T10:00:00Z"
    )
    assert append_learning_snapshot(tmp_path, snapshot) == 1
    assert append_learning_snapshot(tmp_path, snapshot) == 0


def test_multi_instrument_wae_replay_reports_coverage_without_imputation():
    start = datetime(2026, 12, 1, tzinfo=timezone.utc)
    bars = [{
        "bar_close_time": (start + timedelta(minutes=15 * i)).isoformat(),
        "close": 100 + math.sin(i / 3), "closed": True,
    } for i in range(40)]
    result = replay_wae_universe({
        "AAA|XMIL": {"bars": bars, "timeframe": "15m"},
        "BBB|XMIL": {"bars": [], "timeframe": "15m"},
    }, window=32)
    assert result["instruments_total"] == 2
    assert result["by_status"]["AVAILABLE"] == 1
    assert result["by_status"]["NOT_EVALUABLE"] == 1
    assert result["results"]["BBB|XMIL"]["feature"] is None
