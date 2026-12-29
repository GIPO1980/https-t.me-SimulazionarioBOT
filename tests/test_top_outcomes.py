import pandas as pd

from evaluate_top_registry import evaluate_decision, _barrier_result


def test_outcome_evaluator_tracks_directional_return_and_all_matured_horizons():
    captured = pd.Timestamp("2026-11-20T10:00:00Z")
    hourly_index = pd.date_range("2026-11-20T10:00:00Z", periods=8, freq="h")
    hourly = pd.DataFrame({
        "High": [101, 103, 104, 105, 106, 107, 108, 109],
        "Low": [99, 100, 101, 102, 103, 104, 105, 106],
        "Close": [100, 102, 103, 104, 105, 106, 107, 108],
    }, index=hourly_index)
    daily_index = pd.date_range("2026-11-21T00:00:00Z", periods=10, freq="D")
    daily = pd.DataFrame({
        "High": [102 + i for i in range(10)],
        "Low": [99 + i for i in range(10)],
        "Close": [101 + i for i in range(10)],
    }, index=daily_index)
    decision = {
        "cycle_id": "test-cycle",
        "captured_at": captured.isoformat(),
        "candidates": [{
            "symbol": "TEST", "side": "LONG", "status": "excluded",
            "entry_reference": 100, "stop": 98, "target": 105,
            "scanner_version": "unit-test",
        }],
    }
    rows = evaluate_decision(decision, daily, hourly, pd.Timestamp("2026-12-10T00:00:00Z").to_pydatetime())
    horizons = {row["horizon"] for row in rows}
    assert {"1h", "4h", "24h", "3d", "5d", "10d"} <= horizons
    assert all(row["selection_status"] == "excluded" for row in rows)
    assert next(row for row in rows if row["horizon"] == "1h")["directional_return_pct"] > 0


def test_same_daily_bar_touching_stop_and_target_is_ambiguous():
    frame = pd.DataFrame([{"High": 106, "Low": 97, "Close": 101}])
    assert _barrier_result(frame, "LONG", 98, 105) == "ambiguous_same_bar"
