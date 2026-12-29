import pytest

from scanner_ledger import LedgerError, append_events, make_event, scanner_paths
from scanner_validation_snapshot import (
    append_validation_snapshots, make_validation_snapshot,
    read_validation_snapshots,
)


def event():
    return make_event(
        scanner_id="CANDLE",
        listing={"listing_id": "STLAM|XMIL", "ticker": "STLAM", "mic": "XMIL",
                 "currency": "EUR", "isin": "NL00150001Q9"},
        timeframe="15m", bar_close_time="2026-12-01T10:15:00Z",
        event_code="HAMMER", direction="LONG", scanner_version="1.0.0",
        config={"min_history": 20}, details={"volume_ratio": 1.4},
        data_manifest_sha256="a" * 64,
    )


def snapshot(e, **overrides):
    args = dict(
        validation_timeframe="1h",
        requested_at="2026-12-01T11:16:00Z",
        availability_status="AVAILABLE",
        source="TRADINGVIEW",
        resolved_symbol="MIL:STLAM",
        last_candle={
            "open_time": "2026-12-01T10:15:00Z",
            "close_time": "2026-12-01T11:15:00Z",
            "closed": True, "open": 100, "high": 102, "low": 99,
            "close": 101, "volume": 1200,
        },
        price=101.0,
        indicators={"rsi_14": 61.2, "ema_20": 99.8},
        outcome_status="CONFIRMATION",
        outcome_reason="closed_h1_above_reference",
        provider_status="OK",
        source_version="tradingview-sdk-0.5.0",
    )
    args.update(overrides)
    return make_validation_snapshot(e, **args)


def test_snapshot_is_linked_to_m15_and_append_only(tmp_path):
    e = event()
    append_events(tmp_path, "CANDLE", [e])
    row = snapshot(e)
    assert append_validation_snapshots(tmp_path, "CANDLE", [row]) == 1
    assert append_validation_snapshots(tmp_path, "CANDLE", [row]) == 0
    stored = read_validation_snapshots(tmp_path, "CANDLE")
    assert len(stored) == 1
    assert stored[0]["event_id"] == e["event_id"]
    assert stored[0]["last_candle"]["closed"] is True
    assert stored[0]["resolved_symbol"] == "MIL:STLAM"
    assert stored[0]["indicators"]["rsi_14"] == 61.2


def test_conflicting_snapshot_rewrite_is_rejected(tmp_path):
    e = event()
    append_events(tmp_path, "CANDLE", [e])
    first = snapshot(e)
    append_validation_snapshots(tmp_path, "CANDLE", [first])
    changed = dict(first, price=102.0)
    with pytest.raises(LedgerError, match="invalid_snapshot_id"):
        append_validation_snapshots(tmp_path, "CANDLE", [changed])


def test_forming_candle_is_recorded_as_provisional_not_confirmed():
    e = event()
    row = snapshot(
        e,
        requested_at="2026-12-01T10:45:00Z",
        last_candle={"open_time": "2026-12-01T10:15:00Z",
                     "close_time": "2026-12-01T11:15:00Z",
                     "closed": False, "open": 100, "high": 102,
                     "low": 99, "close": 101},
        outcome_status="PROVISIONAL",
    )
    assert row["last_candle"]["closed"] is False
    assert row["outcome_status"] == "PROVISIONAL"


def test_unavailable_provider_is_recorded_without_inventing_data():
    row = make_validation_snapshot(
        event(), validation_timeframe="4h",
        requested_at="2026-12-01T10:30:00Z",
        availability_status="PROVIDER_UNAVAILABLE",
        source="TRADINGVIEW", provider_status="timeout",
    )
    assert row["availability_status"] == "PROVIDER_UNAVAILABLE"
    assert row["resolved_symbol"] is None
    assert row["last_candle"] is None


def test_rejects_non_m15_event_and_lookahead():
    e = event()
    bad = dict(e, timeframe="1h")
    with pytest.raises(LedgerError, match="source_event_must_be_m15"):
        make_validation_snapshot(
            bad, validation_timeframe="1h",
            requested_at="2026-12-01T11:16:00Z",
            availability_status="UNAVAILABLE", source="TRADINGVIEW",
        )
    with pytest.raises(LedgerError, match="requested_before_m15_event"):
        snapshot(e, requested_at="2026-12-01T10:00:00Z")


def test_append_rejects_orphan_event(tmp_path):
    with pytest.raises(LedgerError, match="orphan_validation_snapshot"):
        append_validation_snapshots(tmp_path, "CANDLE", [snapshot(event())])
