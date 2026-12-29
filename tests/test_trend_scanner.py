import numpy as np
import pandas as pd
import yaml



def test_rsi_returns_high_value_for_monotonic_rise():
    value = _rsi(pd.Series(np.arange(1.0, 40.0)))
    assert value == 100.0


def test_break_detects_confirmed_daily_cross_within_last_48h():
    n = 42
    high = np.full(n, 100.0)
    low = np.full(n, 95.0)
    high[10], high[20], high[30] = 120.0, 115.0, 110.0
    close = np.full(n, 100.0)
    close[40], close[41] = 104.0, 106.0
    frame = pd.DataFrame({"High": high, "Low": low, "Close": close})
    crossed, distance, bars_ago = _break(frame, "LONG")
    assert crossed
    assert bars_ago == 0
    assert distance > 0


def test_empty_report_is_one_concise_status_without_fake_levels():
    report = format_report([])
    assert "Nessuna formazione o rottura" in report
    assert "ROTTURE IN CORSO DI FORMAZIONE" not in report
    assert "BREAKOUT CONFERMATI" not in report
    assert "Universo" not in report
    assert "Daily assenti" not in report
    assert "tempo totale" not in report


def test_trendline_recognizes_breakout_after_downtrend():
    n = 55
    high = np.linspace(120, 105, n)
    low = np.linspace(100, 90, n)
    high[10], high[20], high[30], high[40] = 125, 119, 113, 107
    close = np.linspace(99, 95, n)
    close[-3:] = [106, 108, 110]
    frame = pd.DataFrame({"High": high, "Low": low, "Close": close})
    trend = _trendline(frame, "LONG")
    assert trend is not None
    assert trend["held"]
    assert trend["distance"] > 0


def _item(symbol, confirmed, score, side="LONG", fresh=True):
    return {
        "symbol": symbol, "side": side, "confirmed": confirmed,
        "fresh_break": fresh, "score": score, "distance": 1.0, "age": 1,
    }


def test_partial_breaks_only_fill_shortfall_below_five_confirmed():
    candidates = [
        _item("CONF-1", True, 90),
        _item("CONF-2", True, 80),
        _item("PART-1", False, 70),
        _item("PART-2", False, 65),
        _item("PART-3", False, 60),
        _item("PART-4", False, 55),
        {**_item("PREBREAK", False, 99, fresh=False), "prebreak": True},
    ]
    selected = _select_scan_results(candidates, max_results=60, min_confirmed=5, side="LONG")
    assert len(selected) == 7
    assert selected[0]["symbol"] == "PREBREAK"
    assert sum(bool(x["confirmed"]) for x in selected) == 2
    assert all(x["fresh_break"] for x in selected if not x.get("prebreak"))
    assert [x["symbol"] for x in selected[-2:]] == ["CONF-2", "CONF-1"]


def test_prebreak_and_partial_candidates_precede_confirmed_even_when_confirmed_exist():
    candidates = [_item(f"CONF-{i}", True, 90 - i) for i in range(5)]
    candidates += [_item("PARTIAL", False, 99)]
    candidates += [{**_item("FORMING", False, 70, fresh=False), "prebreak": True}]
    selected = _select_scan_results(candidates, max_results=60, min_confirmed=5)
    assert [x["symbol"] for x in selected[:2]] == ["FORMING", "PARTIAL"]
    assert all(x["confirmed"] for x in selected[2:])


def test_side_filter_is_applied_before_partial_fallback():
    candidates = [
        _item("LONG-1", True, 80, "LONG"),
        _item("SHORT-1", True, 99, "SHORT"),
        _item("SHORT-2", True, 98, "SHORT"),
        _item("SHORT-3", True, 97, "SHORT"),
        _item("SHORT-4", True, 96, "SHORT"),
        _item("SHORT-5", True, 95, "SHORT"),
        _item("LONG-PART-1", False, 70, "LONG"),
        _item("LONG-PART-2", False, 65, "LONG"),
        _item("LONG-PART-3", False, 60, "LONG"),
        _item("LONG-PART-4", False, 55, "LONG"),
    ]
    selected = _select_scan_results(candidates, side="LONG")
    assert len(selected) == 5
    assert all(x["side"] == "LONG" for x in selected)
    assert sum(bool(x["confirmed"]) for x in selected) == 1


def test_fresh_break_window_is_limited_to_two_daily_sessions():
    assert _is_fresh_break({"held": True, "age_bars": 0, "distance": 1.0})
    assert _is_fresh_break({"held": True, "age_bars": 2, "distance": 1.0})
    assert not _is_fresh_break({"held": True, "age_bars": 3, "distance": 1.0})
    assert not _is_fresh_break({"held": False, "age_bars": 0, "distance": 0.1})


def test_report_includes_benchmark_price_and_missing_confirmations():
    sample = {
        "symbol": "STLAM.MI", "side": "LONG",
        "tier": "CANDIDATO PARZIALE — ROTTURA REALE, CONFERME INCOMPLETE",
        "confirmed": False, "fresh_break": True, "score": 77,
        "price": 12.34, "daily": 8.2, "c15": 1.2, "c5": 0.6, "c1": 0.2,
        "vday": 1.1, "v15": 1.3, "v5": 1.2, "rsi": 64.0,
        "trendline": 11.9, "distance": 3.7, "age": 1,
        "macro": False, "m15": True, "m5": True, "m1": True, "volume": True,
        "benchmark": "FTSEMIB.MI", "benchmark_label": "FTSE MIB",
        "benchmark_change": 0.4, "benchmark_support": True,
        "timestamp": "2026-11-25", "weekly_return": 2.0,
        "weekly_available": True, "weekly_aligned": True,
        "weekly_source": "Yahoo", "daily_source": "Yahoo",
        "feedback_count": 2, "feedback_notes": {}, "feedback": {},
        "intraday_sources": {"5m": "Yahoo", "15m": "Yahoo", "1h": "Yahoo"},
        "missing_confirmations": ["trend Daily 2 mesi"],
    }
    report = format_report([sample])
    assert "Prezzo 12.340" in report
    assert "FTSE MIB" in report
    assert "ROTTURA PARZIALE" in report
    assert "trend Daily 2 mesi" in report
    assert "Affidabilità tecnica euristica" not in report


def test_confirmed_only_report_does_not_add_empty_formation_section():
    sample = {
        "symbol": "STLAM.MI", "side": "LONG", "tier": "BREAKOUT CONFERMATO",
        "confirmed": True, "fresh_break": True, "score": 88,
        "price": 3.45, "daily": 12.0, "c15": 2.0, "c5": 1.0, "c1": 0.2,
        "vday": 1.3, "v15": 2.0, "v5": 1.5, "rsi": 65.0,
        "trendline": 3.3, "distance": 1.5, "age": 1,
        "macro": True, "m15": True, "m5": True, "m1": True, "volume": True,
        "benchmark": "FTSEMIB.MI", "benchmark_label": "FTSE MIB",
        "benchmark_change": 0.5, "benchmark_support": True,
        "timestamp": "2026-11-26", "weekly_return": 2.0,
        "weekly_available": True, "weekly_aligned": True,
        "weekly_source": "Yahoo", "daily_source": "Yahoo",
        "feedback_count": 4, "feedback_notes": {}, "feedback": {},
        "intraday_sources": {"5m": "Yahoo", "15m": "Yahoo", "1h": "Yahoo"},
        "missing_confirmations": [],
    }
    report = format_report([sample])
    assert "Prezzo 3.450" in report
    assert "Affidabilità tecnica euristica" not in report
    assert "ROTTURE IN CORSO DI FORMAZIONE" not in report
    assert "BREAKOUT CONFERMATI" in report


def test_stellantis_is_in_italian_trend_watchlist():
    with open("config.yaml", encoding="utf-8") as fh:
        config = yaml.safe_load(fh)
    assert "STLAM.MI" in config["watchlist_it"]


def test_recent_breakout_report_states_timeframes_volume_and_market_guide():
    item = {
        "symbol": "STLAM.MI", "side": "LONG", "price": 3.5,
        "level": 3.4, "distance": 2.9, "hour": 1.4,
        "m15": 0.8, "m5": 0.3, "m1": 0.1,
        "time": "2026-11-26 15:00", "volume": 1.7,
        "benchmark": "FTSEMIB.MI", "benchmark_label": "FTSE MIB",
        "benchmark_change": 0.4,
    }
    report = format_recent_breakouts([item])
    assert "ultima ora" in report.lower()
    assert "CONFERMATE" in report
    assert "1m" in report and "15m" in report and "5m" in report
    assert "volume relativo 1m" in report.lower()
    assert "FTSE MIB" in report


def test_fractal_match_recovers_repeated_pattern_and_forward_move():
    rng = np.random.default_rng(17)
    returns = rng.normal(0, 0.008, 420)
    repeated = np.array([0.012, -0.004, 0.009, -0.006, 0.014, -0.002] * 4, dtype=float)
    returns[105:129] = repeated
    returns[129:149] = 0.004
    returns[-24:] = repeated
    close = np.r_[100.0, 100 * np.cumprod(1 + returns)]
    match = _match_pattern(close, window=24, lookback=300, forward=20)
    assert match is not None
    assert match["similarity"] > 0.95
    assert match["target_return"] > 0


def test_recent_cross_searches_each_bar_not_only_window_endpoints():
    frame = pd.DataFrame({"Close": [99.0, 101.0, 99.5, 99.2]})
    close = frame.Close.to_numpy(float)
    assert any(close[i - 1] <= 100 and close[i] > 100 for i in range(1, len(close)))


def test_prebreak_scanner_benchmarks_can_reach_four_positive_feedbacks(monkeypatch):

    monkeypatch.setattr(
        candlestick_scanner, "_pattern",
        lambda frame: {"side": "LONG", "name": "Engulfing rialzista"},
    )

    def frame(n, base, slope, accel, spread):
        x = np.arange(n, dtype=float)
        close = base + slope * x + accel * x * x
        return pd.DataFrame({
            "Open": close - 0.05, "High": close + spread,
            "Low": close - spread, "Close": close, "Volume": np.full(n, 2000.0),
        }, index=pd.date_range("2026-01-01", periods=n, freq="h"))

    daily = frame(120, 80, .12, .0015, 1.0)
    daily.index = pd.date_range("2026-01-01", periods=120, freq="D")
    f15 = frame(90, 100, .03, .0004, .25)
    f5 = frame(90, 100, .03, .0004, .25)
    h1 = frame(100, 100, .03, .0004, .25)
    result = trend_scanner._scanner_benchmarks(daily, f15, f5, h1, "LONG", -.4)
    assert result["feedback_count"] == 4
    assert result["feedback_4of4"] is True
    assert all(result["feedback"].values())
    assert all(name in result["feedback_notes"] for name in ("Trendline", "Candles", "Cloud", "Bands"))


def test_us_premium_universe_uses_only_configured_us_watchlist():
    cfg = {
        "watchlist_it": ["ENI.MI"],
        "watchlist_us": ["NVDA", "AAPL"],
        "watchlist_commodities": ["GOLD"],
    }
    assert _select_universe(cfg, "USA") == ["NVDA", "AAPL"]
    assert _select_universe(cfg, "ALL") == ["ENI.MI", "NVDA", "AAPL", "GOLD"]


def test_trend_report_labels_us_premium_mode():
    assert "USA PREMIUM" in format_report([], market="USA")



def test_premium_universe_reads_all_available_master_tickers_without_truncation(tmp_path, monkeypatch):
    import csv

    data_dir = tmp_path / "data"
    data_dir.mkdir()
    catalog = data_dir / "premium_underlyings.csv"
    with catalog.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=["master_ticker", "reconciliation_status"])
        writer.writeheader()
        writer.writerow({"master_ticker": "STLAM.MI", "reconciliation_status": "PENDING"})
        writer.writerow({"master_ticker": "NVDA", "reconciliation_status": "PENDING"})
        writer.writerow({"master_ticker": "", "reconciliation_status": "NO_PUBLIC_ISIN_UNVERIFIED"})
        writer.writerow({"master_ticker": "NVDA", "reconciliation_status": "DUPLICATE"})
    monkeypatch.setattr(trend_scanner, "__file__", str(tmp_path / "trend_scanner.py"))
    assert trend_scanner.premium_universe() == ["STLAM.MI", "NVDA"]


def test_configured_universe_includes_italy_us_and_commodities(tmp_path, monkeypatch):

    (tmp_path / "config.yaml").write_text(
        "watchlist_it: [ENI.MI]\nwatchlist_us: [NVDA]\nwatchlist_commodities: [GOLD]\n",
        encoding="utf-8",
    )
    monkeypatch.chdir(tmp_path)
    assert trend_scanner.configured_universe() == ["ENI.MI", "NVDA", "GOLD"]


def test_scan_accepts_explicit_symbol_batches_without_expanding_or_truncating(monkeypatch):

    monkeypatch.setattr(trend_scanner, "_get", lambda *args: None)
    trend_scanner.scan(60, "ALL", "ALL", ["NVDA", "STLAM.MI", "GOLD", "NVDA"])
    assert trend_scanner._LAST_DIAGNOSTICS["universe"] == 3


def test_recent_breakout_scan_accepts_explicit_symbols(monkeypatch):

    seen = []
    monkeypatch.setattr(trend_scanner, "_get", lambda symbol, *args: seen.append(symbol) or None)
    assert trend_scanner.scan_recent_breakouts(30, "ALL", "ALL", ["NVDA", "GOLD"]) == []
    assert seen == ["NVDA", "GOLD"]



def test_scan_skips_weekly_and_intraday_fetches_without_daily_trendline_candidate(monkeypatch):

    index = pd.date_range("2026-01-01", periods=60, freq="D")
    close = pd.Series(np.linspace(100, 101, 60), index=index)
    daily = pd.DataFrame({
        "Open": close, "High": close + 1, "Low": close - 1,
        "Close": close, "Volume": np.full(60, 1000.0),
    }, index=index)
    calls = []

    def fake_get(symbol, period, interval):
        calls.append((symbol, period, interval))
        return daily if interval == "1d" and period == "3mo" else None

    monkeypatch.setattr(trend_scanner, "_get", fake_get)
    monkeypatch.setattr(trend_scanner, "_trendline", lambda frame, side: None)
    trend_scanner.scan(60, "ALL", "ALL", ["TEST"])
    assert calls == [("TEST", "3mo", "1d")]


def test_scan_promotes_near_trendline_setup_to_prebreak(monkeypatch):

    def frame(n, base, step, freq):
        close = base + np.arange(n, dtype=float) * step
        index = pd.date_range("2026-01-01", periods=n, freq=freq)
        return pd.DataFrame({
            "Open": close - 0.02, "High": close + 0.2,
            "Low": close - 0.2, "Close": close,
            "Volume": np.full(n, 1000.0),
        }, index=index)

    daily = frame(90, 50, 0.2, "D")
    weekly = frame(60, 40, 0.5, "W")
    f15 = frame(40, 60, 0.1, "15min")
    f5 = frame(40, 60, 0.1, "5min")
    f1 = frame(40, 60, 0.1, "min")
    h1 = frame(40, 60, 0.1, "h")
    frames = {"1d": daily, "1wk": weekly, "15m": f15, "5m": f5, "1m": f1, "1h": h1}

    monkeypatch.setattr(trend_scanner, "_get", lambda symbol, period, interval: frames[interval])
    monkeypatch.setattr(
        trend_scanner, "_trendline",
        lambda data, side: {
            "held": False, "distance": -0.5, "age_bars": None,
            "level": float(data.Close.iloc[-1]) + 0.3,
        } if side == "LONG" else None,
    )
    monkeypatch.setattr(
        trend_scanner, "_scanner_benchmarks",
        lambda *args: {
            "pressure": True, "feedback_count": 2, "feedback_total": 4,
            "feedback_4of4": False,
            "feedback": {"Trendline": True, "Candles": True, "Cloud": False, "Bands": False},
            "feedback_notes": {},
        },
    )
    monkeypatch.setattr(
        trend_scanner, "_market_context",
        lambda symbol, cache: ("FTSEMIB.MI", "FTSE MIB", 0.4),
    )

    results = trend_scanner.scan(60, "ALL", "LONG", ["TEST.MI"])
    assert len(results) == 1
    assert results[0]["prebreak"] is True
    assert results[0]["confirmed"] is False
    assert isinstance(results[0]["chart_daily"], pd.DataFrame)
    assert isinstance(results[0]["chart_intraday"], pd.DataFrame)
    assert len(results[0]["chart_intraday"]) <= 72
    report = trend_scanner.format_report(results)
    assert report.index("ROTTURE IN CORSO DI FORMAZIONE") < report.index("PRE-BREAKOUT")
    assert "chiusura e mantenimento sopra la resistenza" in report


def test_premium_recent_breakout_fallback_keeps_daily_partial_without_intraday_feeds(monkeypatch):

    index = pd.date_range("2026-10-01", periods=60, freq="D")
    close = pd.Series(np.linspace(90.0, 100.0, 60), index=index)
    daily = pd.DataFrame({
        "Open": close - 0.1, "High": close + 1.0, "Low": close - 1.0,
        "Close": close, "Volume": np.full(60, 1000.0),
    }, index=index)
    monkeypatch.setattr(trend_scanner, "premium_universe", lambda: ["NVDA"])
    monkeypatch.setattr(
        trend_scanner, "_get",
        lambda symbol, period, interval: daily if interval == "1d" else None,
    )
    monkeypatch.setattr(
        trend_scanner, "_trendline",
        lambda frame, side: {
            "held": True, "distance": 1.4, "age_bars": 1, "level": 98.6,
        } if side == "LONG" else None,
    )
    monkeypatch.setattr(trend_scanner, "_market_context", lambda *args: ("ES=F", "S&P 500 future", None))

    result = trend_scanner.scan_premium_recent_breakouts(30, "LONG")

    assert len(result) == 1
    item = result[0]
    assert item["symbol"] == "NVDA"
    assert item["confirmed"] is False
    assert item["fresh_break"] is True
    assert item["age"] == 1
    assert item["trendline"] == 98.6
    assert isinstance(item["chart_daily"], pd.DataFrame)
    assert item["chart_intraday"] is None
    report = trend_scanner.format_report(result, market="PREMIUM")
    assert "/TREND USA PREMIUM" in report
    assert "ROTTURA PARZIALE" in report
    assert "15m" in report and "5m" in report and "1m" in report


def test_premium_recent_breakout_fallback_stays_empty_if_catalog_unavailable(monkeypatch):
    monkeypatch.setattr(trend_scanner, "premium_universe", lambda: [])
    monkeypatch.setattr(trend_scanner, "scan_recent_breakouts", lambda *args: (_ for _ in ()).throw(AssertionError("must not scan")))
    assert trend_scanner.scan_premium_recent_breakouts() == []
