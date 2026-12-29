import json
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd

from equity_history_provider import history, load_5m


def _write(path, records):
    path.write_text("".join(json.dumps(x) + "\n" for x in records), encoding="utf-8")


def _bar(ticker, stamp, price):
    return {
        "ticker": ticker, "interval": "5m", "quote_time": stamp.isoformat(),
        "captured_at": (stamp + pd.Timedelta(minutes=6)).isoformat(),
        "open": price - 0.1, "high": price + 0.2, "low": price - 0.2,
        "price": price, "volume": 1000, "source": "Yahoo Finance (yfinance)",
    }


def test_legacy_close_only_rows_and_year_zero_are_not_promoted_to_ohlc(tmp_path):
    path = tmp_path / "history.jsonl"
    now = datetime(2026, 11, 27, 15, 0, tzinfo=timezone.utc)
    records = [
        {"ticker": "NVDA", "interval": "5m", "price": 100, "quote_time": "2026-11-27T14:00:00Z"},
        {"ticker": "NVDA", "baseline": "YEAR_ZERO", "interval": "baseline_snapshot", "price": 99},
    ]
    _write(path, records)
    assert load_5m("NVDA", path, now).empty
    assert history("NVDA", "5m", 1, path, now) is None


def test_5m_history_loads_only_closed_fresh_ohlcv_rows(tmp_path):
    path = tmp_path / "history.jsonl"
    now = datetime(2026, 11, 27, 14, 30, tzinfo=timezone.utc)
    stamps = pd.date_range("2026-11-27T14:00:00Z", periods=5, freq="5min")
    records = [_bar("NVDA", t, 100 + i) for i, t in enumerate(stamps)]
    records += [_bar("AAPL", stamps[-1], 200)]
    records += [_bar("NVDA", stamps[-1] + pd.Timedelta(minutes=10), 110)]  # forming bar
    _write(path, records)
    frame = history("NVDA", "5m", 4, path, now)
    assert frame is not None and len(frame) == 5
    assert list(frame.columns) == ["Open", "High", "Low", "Close", "Volume"]
    assert frame.attrs["base_interval"] == "5m"


def test_15m_aggregation_requires_all_three_constituent_bars(tmp_path):
    path = tmp_path / "history.jsonl"
    now = datetime(2026, 11, 27, 16, 0, tzinfo=timezone.utc)
    stamps = pd.date_range("2026-11-27T14:00:00Z", periods=36, freq="5min")
    records = [_bar("NVDA", t, 100 + i / 10) for i, t in enumerate(stamps)]
    # Remove one constituent from the 14:15 bucket: it must not become a 15m candle.
    records = [x for x in records if x["quote_time"] != "2026-11-27T14:20:00+00:00"]
    _write(path, records)
    frame = history("NVDA", "15m", 1, path, now)
    assert frame is not None
    assert pd.Timestamp("2026-11-27T14:15:00Z") not in frame.index
    assert all((frame.index + pd.Timedelta(minutes=15)) <= pd.Timestamp(now))


def test_1h_aggregation_is_not_available_without_twelve_complete_5m_bars(tmp_path):
    path = tmp_path / "history.jsonl"
    now = datetime(2026, 11, 27, 15, 0, tzinfo=timezone.utc)
    stamps = pd.date_range("2026-11-27T14:00:00Z", periods=11, freq="5min")
    _write(path, [_bar("NVDA", t, 100 + i) for i, t in enumerate(stamps)])
    assert history("NVDA", "1h", 1, path, now) is None


def test_1h_aggregation_uses_complete_us_session_aligned_buckets(tmp_path):
    path = tmp_path / "history.jsonl"
    now = datetime(2026, 11, 27, 16, 30, tzinfo=timezone.utc)
    day_one = pd.date_range("2026-11-26T14:30:00Z", periods=78, freq="5min")
    day_two = pd.date_range("2026-11-27T14:30:00Z", periods=24, freq="5min")
    records = [_bar("NVDA", stamp, 100 + i / 100) for i, stamp in enumerate(list(day_one) + list(day_two))]
    _write(path, records)
    frame = history("NVDA", "1h", 8, path, now)
    assert frame is not None and len(frame) == 8
    assert frame.index[-1] == pd.Timestamp("2026-11-27T15:30:00Z")
    assert all((frame.index + pd.Timedelta(hours=1)) <= pd.Timestamp(now))


def test_default_us_ledger_reads_latest_private_github_file(monkeypatch, tmp_path):
    import equity_history_provider as provider
    now = datetime(2026, 11, 27, 14, 30, tzinfo=timezone.utc)
    path = tmp_path / "snapshot.jsonl"
    monkeypatch.setattr(provider, "HISTORY", path)
    monkeypatch.setattr(provider, "REMOTE_URL", "https://api.example/usa-history.jsonl")
    monkeypatch.setattr(provider, "REMOTE_TOKEN", "test-token")
    monkeypatch.setattr(provider, "_CACHE_KEY", None)
    monkeypatch.setattr(provider, "_CACHE_FRAMES", {})
    stamps = pd.date_range("2026-11-27T14:00:00Z", periods=5, freq="5min")
    payload = "".join(json.dumps(_bar("NVDA", stamp, 100 + i)) + "\n" for i, stamp in enumerate(stamps))
    class Response:
        status_code = 200
        headers = {"ETag": "test-etag"}
        text = payload
        def raise_for_status(self): pass
    seen = {}
    def fake_get(*args, **kwargs):
        seen.update(kwargs.get("headers", {}))
        return Response()
    monkeypatch.setattr(provider, "_REMOTE_ETAG", None)
    monkeypatch.setattr(provider, "_REMOTE_BODY", None)
    monkeypatch.setattr(provider.requests, "get", fake_get)
    frame = provider.load_5m("NVDA", path, now)
    assert len(frame) == 5
    assert frame.attrs["source"] == "GitHub authenticated USA append-only ledger"
    assert seen["Authorization"] == "Bearer test-token" and seen["Accept"] == "application/vnd.github.raw"


def test_remote_failure_uses_local_snapshot_without_inventing_bars(monkeypatch, tmp_path):
    import equity_history_provider as provider
    now = datetime(2026, 11, 27, 14, 30, tzinfo=timezone.utc)
    path = tmp_path / "snapshot.jsonl"
    stamps = pd.date_range("2026-11-27T14:00:00Z", periods=5, freq="5min")
    _write(path, [_bar("NVDA", stamp, 100 + i) for i, stamp in enumerate(stamps)])
    monkeypatch.setattr(provider, "HISTORY", path)
    monkeypatch.setattr(provider, "REMOTE_URL", "https://api.example/usa-history.jsonl")
    monkeypatch.setattr(provider, "REMOTE_TOKEN", "test-token")
    monkeypatch.setattr(provider, "_CACHE_KEY", None)
    monkeypatch.setattr(provider, "_CACHE_FRAMES", {})
    monkeypatch.setattr(provider, "_REMOTE_ETAG", None)
    monkeypatch.setattr(provider, "_REMOTE_BODY", None)
    def fail(*args, **kwargs): raise OSError("offline")
    monkeypatch.setattr(provider.requests, "get", fail)
    frame = provider.load_5m("NVDA", path, now)
    assert len(frame) == 5
    assert frame.attrs["source"] == "local USA append-only ledger (fallback)"
