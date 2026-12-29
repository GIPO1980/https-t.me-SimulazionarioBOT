import csv
import os

import numpy as np
import pandas as pd



def sample_daily(gap_side="UP", filled=False):
    idx = pd.date_range("2026-11-02", periods=22, freq="B", tz="Europe/Rome")
    close = np.linspace(90.0, 100.0, len(idx))
    frame = pd.DataFrame({
        "Open": close - 0.2,
        "High": close + 1.0,
        "Low": close - 1.0,
        "Close": close,
        "Volume": 10000,
    }, index=idx)
    prev = float(frame["Close"].iloc[-2])
    if gap_side == "UP":
        frame.iloc[-1, frame.columns.get_loc("Open")] = prev * 1.04
        frame.iloc[-1, frame.columns.get_loc("High")] = prev * 1.06
        frame.iloc[-1, frame.columns.get_loc("Low")] = prev * (0.995 if filled else 1.005)
        frame.iloc[-1, frame.columns.get_loc("Close")] = prev * 1.01
    else:
        frame.iloc[-1, frame.columns.get_loc("Open")] = prev * 0.96
        frame.iloc[-1, frame.columns.get_loc("Low")] = prev * 0.94
        frame.iloc[-1, frame.columns.get_loc("High")] = prev * (1.005 if filled else 0.995)
        frame.iloc[-1, frame.columns.get_loc("Close")] = prev * 0.99
    return frame


def sample_intraday(gap_side="UP", approaching=True):
    idx = pd.date_range("2026-11-27 09:00", periods=12, freq="15min", tz="Europe/Rome")
    if gap_side == "UP":
        values = np.linspace(101.5, 100.5, len(idx)) if approaching else np.linspace(100.5, 101.5, len(idx))
    else:
        values = np.linspace(98.5, 99.5, len(idx)) if approaching else np.linspace(99.5, 98.5, len(idx))
    return pd.DataFrame({
        "Open": values - 0.05, "High": values + 0.1, "Low": values - 0.1,
        "Close": values, "Volume": 1000,
    }, index=idx)


def test_detects_unfilled_up_gap_and_gap_down():
    up = gap_scanner._gap_candidates(sample_daily("UP"))
    down = gap_scanner._gap_candidates(sample_daily("DOWN"))
    assert up and up[-1]["gap_side"] == "UP"
    assert down and down[-1]["gap_side"] == "DOWN"
    assert up[-1]["fill_price"] < up[-1]["gap_open"]
    assert down[-1]["fill_price"] > down[-1]["gap_open"]


def test_ignores_gaps_already_filled():
    assert gap_scanner._gap_candidates(sample_daily("UP", filled=True)) == []
    assert gap_scanner._gap_candidates(sample_daily("DOWN", filled=True)) == []


def test_reports_older_open_gap_when_price_approaching():
    daily = sample_daily("UP")
    fill = float(daily["Close"].iloc[-2])
    next_day = daily.index[-1] + pd.offsets.BDay(1)
    current = float(sample_intraday("UP", True)["Close"].iloc[-2])
    daily.loc[next_day] = {
        "Open": current + 0.1, "High": current + 0.8,
        "Low": fill * 1.005, "Close": current, "Volume": 12000,
    }
    candidates = gap_scanner._gap_candidates(daily)
    item = gap_scanner._approach("XYZ", daily, sample_intraday("UP", True), candidates)
    assert item is not None
    assert item["gap_side"] == "UP"
    assert item["moving_toward"] is True
    assert item["age_sessions"] == 1
    assert item["distance_pct"] < 1.2
    assert item["status"] == "IN AVVICINAMENTO"
    assert gap_scanner._approach("XYZ", daily, sample_intraday("UP", False), candidates) is None

def test_gap_down_approach_is_measured_in_opposite_direction():
    daily = sample_daily("DOWN")
    candidates = gap_scanner._gap_candidates(daily)
    item = gap_scanner._approach("XYZ", daily, sample_intraday("DOWN", True), candidates)
    assert item is not None
    assert item["gap_side"] == "DOWN"
    assert item["moving_toward"] is True


def test_universe_includes_verified_italy_midcap_and_us_but_excludes_indices(tmp_path):
    path = tmp_path / "master.csv"
    rows = [
        {"ticker": "AAA.MI", "exchange": "Borsa Italiana", "isin_status": "verified", "universe": "FTSE Italia Mid Cap"},
        {"ticker": "BBB", "exchange": "NASDAQ", "isin_status": "verified", "universe": "USA"},
        {"ticker": "CCC", "exchange": "NYSE", "isin_status": "verified", "universe": "USA"},
        {"ticker": "^FTMIB", "exchange": "Borsa Italiana", "isin_status": "verified", "universe": "INDEX"},
        {"ticker": "DDD", "exchange": "NASDAQ", "isin_status": "unverified", "universe": "USA"},
    ]
    with path.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)
    assert gap_scanner.load_universe(path) == ["AAA.MI", "BBB", "CCC"]


def test_gap_chart_is_created_as_png(tmp_path):
    daily = sample_daily("UP")
    item = gap_scanner._approach("XYZ", daily, sample_intraday("UP", True), gap_scanner._gap_candidates(daily))
    path = tmp_path / "gap.png"
    assert gap_scanner.plot_gap_chart([item], str(path)) == str(path)
    assert path.exists() and path.stat().st_size > 1000



def test_reports_new_unfilled_gap_even_before_price_turns_toward_fill():
    daily = sample_daily("UP")
    candidates = gap_scanner._gap_candidates(daily)
    item = gap_scanner._approach("XYZ", daily, sample_intraday("UP", False), candidates)
    assert item is not None
    assert item["is_new_gap"] is True
    assert item["status"] == "NUOVO GAP — ANCORA APERTO"
    assert item["moving_toward"] is False



def test_scan_fetches_intraday_only_after_daily_gap_filter(monkeypatch):
    calls = []
    no_gap = sample_daily("UP")
    no_gap.iloc[-1, no_gap.columns.get_loc("Open")] = float(no_gap["Close"].iloc[-2]) * 1.001
    has_gap = sample_daily("UP")

    def fake_history(symbol, period, interval, **kwargs):
        calls.append((symbol, interval))
        if interval == "1d":
            return no_gap.copy() if symbol == "NO_GAP" else has_gap.copy()
        return sample_intraday("UP", True)

    monkeypatch.setattr(gap_scanner.market_data_hub, "history", fake_history)
    items = gap_scanner.scan(10, symbols=["NO_GAP", "HAS_GAP"], workers=2)
    assert [item["symbol"] for item in items] == ["HAS_GAP"]
    assert ("NO_GAP", "15m") not in calls
    assert ("HAS_GAP", "15m") in calls
    assert calls.count(("NO_GAP", "1d")) == 1
    assert calls.count(("HAS_GAP", "1d")) == 1


def test_gap_fill_progress_is_direction_aware_and_clamped():
    up = {"gap_side": "UP", "gap_low": 100.0, "gap_high": 104.0, "price": 102.0}
    down = {"gap_side": "DOWN", "gap_low": 96.0, "gap_high": 100.0, "price": 98.0}
    assert gap_scanner._gap_fill_progress(up) == 50.0
    assert gap_scanner._gap_fill_progress(down) == 50.0
    up["price"] = 105.0
    down["price"] = 95.0
    assert gap_scanner._gap_fill_progress(up) == 0.0
    assert gap_scanner._gap_fill_progress(down) == 0.0


def test_gap_chart_uses_ohlc_candles_and_gap_zone(tmp_path):
    daily = sample_daily("DOWN")
    item = gap_scanner._approach(
        "XYZ", daily, sample_intraday("DOWN", True), gap_scanner._gap_candidates(daily)
    )
    path = tmp_path / "gap-candles.png"
    assert gap_scanner.plot_gap_chart([item], str(path)) == str(path)
    assert path.exists() and path.stat().st_size > 1000



def test_gap_fill_progress_reaches_full_fill_at_previous_close():
    up = {"gap_side": "UP", "gap_low": 100.0, "gap_high": 104.0, "price": 100.0}
    down = {"gap_side": "DOWN", "gap_low": 96.0, "gap_high": 100.0, "price": 100.0}
    assert gap_scanner._gap_fill_progress(up) == 100.0
    assert gap_scanner._gap_fill_progress(down) == 100.0


def test_premarket_gap_is_indicative_and_uses_previous_close():
    from datetime import datetime
    from zoneinfo import ZoneInfo
    daily = sample_daily("UP")
    idx = pd.date_range("2026-11-27 07:00", periods=5, freq="5min", tz="America/New_York")
    prices = np.array([102.0, 102.2, 102.4, 102.5, 102.6])
    extended = pd.DataFrame({
        "Open": prices - 0.05, "High": prices + 0.1,
        "Low": prices - 0.1, "Close": prices, "Volume": [100, 120, 130, 140, 150],
    }, index=idx)
    now = datetime(2026, 11, 27, 7, 25, tzinfo=ZoneInfo("America/New_York"))
    item = gap_scanner._premarket_candidate("XYZ", daily, extended, now=now, min_gap_pct=0.1)
    assert item is not None
    assert item["session_type"] == "PREMARKET"
    assert item["status"].startswith("PRE-MARKET")
    assert item["gap_open"] == item["price"] == 102.6
    assert item["fill_price"] == float(daily["Close"].iloc[-1])
    assert item["premarket_volume"] == 640


def test_premarket_rejects_stale_or_post_open_quotes():
    from datetime import datetime
    from zoneinfo import ZoneInfo
    daily = sample_daily("UP")
    idx = pd.date_range("2026-11-27 07:00", periods=3, freq="5min", tz="America/New_York")
    prices = np.array([102.0, 102.2, 102.4])
    extended = pd.DataFrame({
        "Open": prices, "High": prices + .1, "Low": prices - .1,
        "Close": prices, "Volume": 100,
    }, index=idx)
    stale_now = datetime(2026, 11, 27, 8, 0, tzinfo=ZoneInfo("America/New_York"))
    after_open = datetime(2026, 11, 27, 9, 31, tzinfo=ZoneInfo("America/New_York"))
    assert gap_scanner._premarket_candidate("XYZ", daily, extended, now=stale_now) is None
    assert gap_scanner._premarket_candidate("XYZ", daily, extended, now=after_open) is None


def test_premarket_report_never_calls_indicative_price_official_open():
    item = {
        "symbol": "XYZ", "gap_side": "UP", "gap_pct": 2.0,
        "gap_open": 102.0, "fill_price": 100.0, "price": 102.0,
        "distance_pct": 2.0, "age_sessions": 0, "recent_change_pct": 0.5,
        "moving_toward": False, "timestamp": "2026-11-27T07:25:00-05:00",
        "status": "PRE-MARKET — GAP POTENZIALE, NON CONFERMATO",
        "session_type": "PREMARKET", "premarket_volume": 640,
        "quote_age_minutes": 0.0,
    }
    report = gap_scanner.format_report([item])
    assert "PRE-MARKET" in report
    assert "Prezzo pre-market indicativo" in report
    assert "non è il prezzo ufficiale di apertura" in report
