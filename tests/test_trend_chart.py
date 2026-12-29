import numpy as np
import pandas as pd

import trend_chart


def _candles(periods=36, freq="15min"):
    index = pd.date_range("2026-11-30 09:00", periods=periods, freq=freq)
    close = np.linspace(0.75, 0.785, periods)
    return pd.DataFrame({
        "Open": close - 0.001,
        "High": close + 0.002,
        "Low": close - 0.002,
        "Close": close,
        "Volume": np.linspace(1000, 1800, periods),
    }, index=index)


def test_partial_break_generates_branded_png_with_existing_closed_candles(tmp_path, monkeypatch):
    import matplotlib.axes
    bands = []
    original_axhspan = matplotlib.axes.Axes.axhspan

    def capture_band(self, ymin, ymax, *args, **kwargs):
        bands.append((ymin, ymax, kwargs.get("label")))
        return original_axhspan(self, ymin, ymax, *args, **kwargs)

    monkeypatch.setattr(matplotlib.axes.Axes, "axhspan", capture_band)
    labels = []
    monkeypatch.setattr(trend_chart, "add_project_logo", lambda fig, label=None, **kwargs: labels.append(label))
    monkeypatch.setattr(trend_chart, "add_project_legend", lambda *args, **kwargs: None)
    output = tmp_path / "cir-trend.png"
    item = {
        "symbol": "CIR.MI",
        "side": "LONG",
        "confirmed": False,
        "prebreak": False,
        "price": 0.782,
        "trendline": 0.766,
        "distance": 2.10,
        "c15": -0.51,
        "c5": 0.65,
        "chart_daily": _candles(60, "D"),
        "chart_intraday": _candles(),
    }

    result = trend_chart.plot_trend_chart(item, str(output))

    assert result == str(output)
    assert output.is_file()
    assert output.stat().st_size > 1000
    assert any("ROTTURA PARZIALE — DA CONFERMARE" in label for label in labels)
    assert len(bands) == 1
    assert bands[0][0] == 0.766
    assert bands[0][1] == 0.782
    assert bands[0][2] == "AREA DISTANZA 0.016"


def test_chart_falls_back_to_daily_candles_when_intraday_is_missing(tmp_path, monkeypatch):
    monkeypatch.setattr(trend_chart, "add_project_logo", lambda *args, **kwargs: None)
    monkeypatch.setattr(trend_chart, "add_project_legend", lambda *args, **kwargs: None)
    output = tmp_path / "daily-fallback.png"
    item = {
        "symbol": "CIR.MI",
        "side": "LONG",
        "confirmed": False,
        "prebreak": False,
        "price": 0.782,
        "level": 0.766,
        "distance": 2.10,
        "chart_daily": _candles(40, "D"),
        "chart_intraday": None,
    }

    assert trend_chart.plot_trend_chart(item, str(output)) == str(output)
    assert output.is_file() and output.stat().st_size > 1000


def test_chart_returns_none_without_real_ohlcv_frames():
    assert trend_chart.plot_trend_chart({
        "symbol": "CIR.MI", "side": "LONG", "price": 0.782,
        "trendline": 0.766, "chart_intraday": None, "chart_daily": None,
    }) is None
