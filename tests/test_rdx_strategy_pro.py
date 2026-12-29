from datetime import datetime, timezone, timedelta

import numpy as np
import pandas as pd
import pytest

from rdx_strategy_pro import analyze_rdx, EMA_PAIRS


def make_frame(n=700):
    end = pd.Timestamp.now(tz="UTC").floor("5min") - pd.Timedelta(minutes=10)
    idx = pd.date_range(end=end, periods=n, freq="5min")
    x = np.arange(n, dtype=float)
    close = 100 + x * 0.015 + np.sin(x / 8) * 0.4
    open_ = close - np.sin(x) * 0.08
    high = np.maximum(open_, close) + 0.15
    low = np.minimum(open_, close) - 0.15
    return pd.DataFrame({"open":open_, "high":high, "low":low, "close":close, "volume":1000+x}, index=idx)


def test_all_eight_ema_and_four_pairs_are_returned():
    result = analyze_rdx("SIMBOLO_SCELTO_DAL_TEST", make_frame())
    assert len(result["ema"]) == 8
    assert set(result["pairs"]) == {"3/7", "9/21", "50/100", "150/200"}
    assert result["acquisition_count_by_rdx"] == 0


def test_long_ema_warmup_is_not_mislabelled_stable():
    result = analyze_rdx("SIMBOLO_SCELTO_DAL_TEST", make_frame(250))
    assert result["ema"]["200"]["quality"] == "WARMUP_IN_PROGRESS"
    assert result["pairs"]["150/200"]["quality"] == "WARMUP_IN_PROGRESS"


def test_long_ema_becomes_stable_only_after_three_spans():
    result = analyze_rdx("SIMBOLO_SCELTO_DAL_TEST", make_frame(650))
    assert result["ema"]["200"]["quality"] == "WARMUP_COMPLETE_NOT_SIGNAL_CERTIFICATION"
    assert result["pairs"]["150/200"]["quality"] == "WARMUP_COMPLETE_NOT_SIGNAL_CERTIFICATION"


def test_incomplete_last_candle_is_excluded():
    f = make_frame(20)
    now = datetime.now(timezone.utc)
    # Sposta l'ultima barra chiusa a floor-5m e aggiunge quella corrente incompleta.
    floor = pd.Timestamp.now(tz="UTC").floor("5min")
    last = f.iloc[-1].copy()
    f.loc[floor - pd.Timedelta(minutes=5)] = last
    f.loc[floor] = last
    result = analyze_rdx("SIMBOLO_SCELTO_DAL_TEST", f, now=now)
    assert result["bars_closed"] == len(f) - 1


def test_ema_fast_slow_cross_up_is_detected():
    frame = make_frame(30)
    close = np.full(30, 100.0)
    close[-1] = 110.0
    frame["open"] = close
    frame["high"] = close + 0.1
    frame["low"] = close - 0.1
    frame["close"] = close
    result = analyze_rdx("SIMBOLO_SCELTO_DAL_TEST", frame)
    assert result["pairs"]["3/7"]["cross"] == "CROSS_UP"


def test_ema_fast_slow_cross_down_is_detected():
    frame = make_frame(30)
    close = np.full(30, 100.0)
    close[-1] = 90.0
    frame["open"] = close
    frame["high"] = close + 0.1
    frame["low"] = close - 0.1
    frame["close"] = close
    result = analyze_rdx("SIMBOLO_SCELTO_DAL_TEST", frame)
    assert result["pairs"]["3/7"]["cross"] == "CROSS_DOWN"


def test_insufficient_closed_bars_fail_closed():
    with pytest.raises(ValueError, match="insufficient_closed_bars"):
        analyze_rdx("SIMBOLO_SCELTO_DAL_TEST", make_frame(2))


def test_report_values_are_from_same_analysis_result():
    from rdx_strategy_pro import format_report
    result = analyze_rdx("SIMBOLO_SCELTO_DAL_TEST", make_frame())
    report = format_report(result)
    assert f"{result['last_close']:.6g}" in report
    for a, b in EMA_PAIRS:
        assert f"EMA {a}/{b}:" in report


def test_fibonacci_has_standard_intermediate_and_extension_levels():
    from rdx_strategy_pro import _fibonacci_analysis
    result = _fibonacci_analysis(make_frame(120))
    assert result["status"] == "CONFIRMED_SWING"
    labels = {item["label"] for item in result["levels"]}
    assert {"23,6%", "38,2%", "50%", "61,8%", "78,6%", "127,2%", "161,8%"} <= labels
    assert {"10%", "20%", "30%", "40%", "60%", "70%", "80%", "90%"} <= labels
    assert all(np.isfinite(item["price"]) for item in result["levels"])


def test_crossover_history_contains_zone_and_historical_price():
    result = analyze_rdx("SIMBOLO_SCELTO_DAL_TEST", make_frame(700))
    for event in result["crossover_history"]:
        assert event["pair"] in {"3/7", "9/21", "50/100", "150/200"}
        assert event["direction"] in {"CROSS_UP", "CROSS_DOWN"}
        assert event["zone"] and event["comment"]
        assert np.isfinite(event["price"])


def test_report_includes_fibonacci_prices_and_crossover_chronology():
    from rdx_strategy_pro import format_report
    result = analyze_rdx("SIMBOLO_SCELTO_DAL_TEST", make_frame(700))
    report = format_report(result)
    assert "FIBONACCI" in report
    assert "CRONOLOGIA INCROCI EMA" in report
    if result["fibonacci"]["levels"]:
        assert f"{result['fibonacci']['levels'][0]['price']:.8g}" in report


def test_png_and_reports_are_created_from_selected_dataframe(tmp_path):
    from rdx_strategy_pro import build_rdx_artifacts
    frame = make_frame(120)
    artifacts = build_rdx_artifacts(
        "SIMBOLO_SCELTO_DAL_TEST", frame,
        download_root=tmp_path,
    )
    from pathlib import Path
    png = Path(artifacts["png_path"])
    txt = Path(artifacts["txt_path"])
    js = Path(artifacts["json_path"])
    manifest = Path(artifacts["manifest_path"])
    assert png.is_file() and png.stat().st_size > 1000
    assert txt.is_file() and js.is_file() and manifest.is_file()
    assert artifacts["sha256"]["png"]
    assert f"{artifacts['result']['last_close']:.6g}" in txt.read_text(encoding="utf-8")
