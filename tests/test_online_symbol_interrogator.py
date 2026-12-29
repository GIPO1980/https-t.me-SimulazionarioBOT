import pandas as pd
import pytest

import online_symbol_interrogator as online


def _bars(index):
    return pd.DataFrame({
        "Open": [10.0] * len(index), "High": [11.0] * len(index),
        "Low": [9.0] * len(index), "Close": [10.5] * len(index),
        "Volume": [100.0] * len(index),
    }, index=index)


def test_online_interrogation_uses_existing_hub_and_is_memory_only(monkeypatch):
    calls = []
    idx = pd.date_range("2026-12-19 10:00", periods=4, freq="min", tz="UTC")

    def fake(symbol, period, interval, kwargs):
        calls.append((symbol, interval, period))
        return _bars(idx)

    monkeypatch.setattr(online.market_data_hub, "_provider_history", fake)
    result = online.interrogate_online(
        "XYZ", intervals=("1m",), now="2026-12-19T10:04:00Z"
    )["1m"]

    assert calls == [("XYZ", "1m", "7d")]
    assert result.status == "ONLINE_PROVIDER_ONLY"
    assert result.bars_received == 4
    assert result.bars_closed == 4
    assert result.frame.attrs["identity_status"] == "NOT_VERIFIED"
    assert result.frame.attrs["persistence"] == "MEMORY_ONLY"


def test_current_forming_bar_is_excluded(monkeypatch):
    idx = pd.date_range("2026-12-19 10:00", periods=4, freq="min", tz="UTC")
    monkeypatch.setattr(online.market_data_hub, "_provider_history", lambda *a, **k: _bars(idx))
    result = online.interrogate_online(
        "XYZ", intervals=("1m",), now="2026-12-19T10:03:30Z"
    )["1m"]
    assert result.bars_closed == 3


def test_duplicate_timestamps_are_deduplicated(monkeypatch):
    idx = pd.DatetimeIndex([
        "2026-12-19T10:00:00Z", "2026-12-19T10:00:00Z",
        "2026-12-19T10:01:00Z", "2026-12-19T10:02:00Z",
    ])
    monkeypatch.setattr(online.market_data_hub, "_provider_history", lambda *a, **k: _bars(idx))
    result = online.interrogate_online(
        "XYZ", intervals=("1m",), now="2026-12-19T10:04:00Z"
    )["1m"]
    assert result.duplicates_removed == 1
    assert result.bars_closed == 3


@pytest.mark.parametrize("symbol", ["", "bad symbol", "A/B", "X" * 33])
def test_invalid_symbols_rejected(symbol):
    with pytest.raises(online.OnlineInterrogationError):
        online.normalize_symbol(symbol)


def test_minute_provider_window_is_capped_to_seven_days():
    assert online._ALLOWED_INTERVALS["1m"][0] == "7d"


def test_identity_is_never_claimed_from_provider_symbol_match(monkeypatch):
    idx = pd.date_range("2026-12-19 10:00", periods=4, freq="min", tz="UTC")
    monkeypatch.setattr(online.market_data_hub, "_provider_history", lambda *a, **k: _bars(idx))
    result = online.interrogate_online(
        "XYZ", intervals=("1m",), now="2026-12-19T10:04:00Z"
    )["1m"]
    assert result.frame.attrs["identity_status"] == "NOT_VERIFIED"


def test_non_finite_ohlcv_is_rejected(monkeypatch):
    idx = pd.date_range("2026-12-19 10:00", periods=2, freq="min", tz="UTC")
    frame = _bars(idx)
    frame.iloc[0, frame.columns.get_loc("Close")] = float("inf")
    monkeypatch.setattr(online.market_data_hub, "_provider_history", lambda *a, **k: frame)
    result = online.interrogate_online(
        "XYZ", intervals=("1m",), now="2026-12-19T10:03:00Z"
    )["1m"]
    assert result.status == "ONLINE_ERROR"
    assert "OnlineInterrogationError" in result.note
