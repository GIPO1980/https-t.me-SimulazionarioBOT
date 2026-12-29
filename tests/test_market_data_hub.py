import threading
import time

import pandas as pd

import market_data_hub as hub


def test_periods_with_same_interval_share_one_wider_fetch(monkeypatch):
    calls = []

    def fake(symbol, period, interval, kwargs):
        calls.append((symbol, period, interval))
        idx = pd.date_range("2026-01-01", periods=400, freq="D", tz="UTC")
        return pd.DataFrame({"Open": 10.0, "High": 11.0, "Low": 9.0,
                             "Close": 10.5, "Volume": 100.0}, index=idx)

    hub.clear_cache()
    monkeypatch.setattr(hub, "_provider_history", fake)
    a = hub.history("XYZ", period="9mo", interval="1d")
    b = hub.history("XYZ", period="3mo", interval="1d")
    assert len(calls) == 1
    assert len(a) >= len(b) > 0
    assert calls[0] == ("XYZ", "2y", "1d")


def test_concurrent_identical_requests_are_coalesced(monkeypatch):
    calls = []
    lock = threading.Lock()

    def fake(symbol, period, interval, kwargs):
        with lock:
            calls.append(symbol)
        time.sleep(0.08)
        idx = pd.date_range("2026-11-20", periods=8, freq="5min", tz="UTC")
        return pd.DataFrame({"Open": 10.0, "High": 11.0, "Low": 9.0,
                             "Close": 10.5, "Volume": 100.0}, index=idx)

    hub.clear_cache()
    monkeypatch.setattr(hub, "_provider_history", fake)
    results = []
    threads = [threading.Thread(target=lambda: results.append(
        hub.history("XYZ", period="5d", interval="5m"))) for _ in range(8)]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join()
    assert len(calls) == 1
    assert len(results) == 8
    assert all(len(frame) == 8 for frame in results)


def test_returned_frames_are_defensive_copies(monkeypatch):
    def fake(symbol, period, interval, kwargs):
        idx = pd.date_range("2026-11-20", periods=4, freq="D", tz="UTC")
        return pd.DataFrame({"Close": [1.0, 2.0, 3.0, 4.0]}, index=idx)

    hub.clear_cache()
    monkeypatch.setattr(hub, "_provider_history", fake)
    first = hub.history("XYZ", period="1y", interval="1d")
    first.iloc[-1, 0] = -999
    second = hub.history("XYZ", period="1y", interval="1d")
    assert second.iloc[-1, 0] == 4.0


def test_supported_yahoo_windows_are_normalized():
    assert hub._fetch_period("9mo", "1d") == "2y"
    assert hub._fetch_period("60d", "5m") == "60d"
    assert hub._fetch_period("1d", "1m") == "7d"
    assert hub._fetch_period("60d", "15m") == "60d"


def test_company_news_is_fetched_once_for_parallel_directional_scans(monkeypatch):
    calls = []

    def fake(symbol):
        calls.append(symbol)
        time.sleep(0.05)
        return [{"title": "Sample"}]

    hub._NEWS_CACHE.clear()
    monkeypatch.setattr(hub, "_provider_news", fake)
    results = []
    threads = [threading.Thread(target=lambda: results.append(hub.news("XYZ"))) for _ in range(6)]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join()
    assert calls == ["XYZ"]
    assert all(items[0]["title"] == "Sample" for items in results)


def test_cache_reports_bytes_and_respects_budget(monkeypatch):
    hub.clear_cache()
    monkeypatch.setattr(hub, "_CACHE_MAX_BYTES", 2_000)

    def fake(symbol, period, interval, kwargs):
        idx = pd.date_range("2026-01-01", periods=30, freq="D", tz="UTC")
        return pd.DataFrame({"Close": [float(i) for i in range(30)]}, index=idx)

    monkeypatch.setattr(hub, "_provider_history", fake)
    hub.history("AAA", period="1y", interval="1d")
    info = hub.cache_info()
    assert info["bytes"] <= info["max_bytes"]
    assert info["max_bytes"] == 2_000
    hub.clear_cache()
    assert hub.cache_info()["bytes"] == 0


def test_oversized_frame_is_returned_but_not_cached(monkeypatch):
    hub.clear_cache()
    monkeypatch.setattr(hub, "_CACHE_MAX_BYTES", 100)

    def fake(symbol, period, interval, kwargs):
        idx = pd.date_range("2026-01-01", periods=30, freq="D", tz="UTC")
        return pd.DataFrame({"Close": [float(i) for i in range(30)]}, index=idx)

    monkeypatch.setattr(hub, "_provider_history", fake)
    frame = hub.history("BIG", period="1y", interval="1d")
    assert len(frame) == 30
    assert hub.cache_info()["entries"] == 0
    assert hub.cache_info()["bytes"] == 0
