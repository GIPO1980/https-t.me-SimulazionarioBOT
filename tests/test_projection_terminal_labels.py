import numpy as np
import pandas as pd

import projections


def _daily_frame(periods=65):
    index = pd.bdate_range("2026-08-03", periods=periods)
    x = np.arange(periods, dtype=float)
    close = 25.0 + 0.045 * x + 0.55 * np.sin(x / 4.2)
    return pd.DataFrame({
        "Open": close - 0.08,
        "High": close + 0.42,
        "Low": close - 0.38,
        "Close": close,
        "Volume": 100_000 + 900 * x,
    }, index=index)


def _capture_annotations(monkeypatch):
    import matplotlib.axes

    captured = []
    original = matplotlib.axes.Axes.annotate

    def capture(self, text, xy, *args, **kwargs):
        captured.append((str(text), xy))
        return original(self, text, xy, *args, **kwargs)

    monkeypatch.setattr(matplotlib.axes.Axes, "annotate", capture)
    return captured


def _quiet_branding(monkeypatch, module):
    monkeypatch.setattr(module, "add_project_logo", lambda *args, **kwargs: None)
    monkeypatch.setattr(module, "add_project_legend", lambda *args, **kwargs: None)


def test_volume_projection_labels_only_the_furthest_date(tmp_path, monkeypatch):
    _quiet_branding(monkeypatch, projections)
    annotations = _capture_annotations(monkeypatch)
    output = tmp_path / "volume.png"

    projections._plot_volume(_daily_frame(), "TEST", str(output))

    assert output.is_file() and output.stat().st_size > 1000
    assert len(annotations) == 1
    text, xy = annotations[0]
    q = _daily_frame().tail(42)
    close = q.Close.astype(float)
    atr = float((q.High - q.Low).rolling(14).mean().iloc[-1])
    slope = float(np.polyfit(np.arange(len(close)), close, 1)[0])
    expected = np.clip(
        float(close.iloc[-1]) + slope * np.arange(1, 6),
        float(close.iloc[-1]) - 1.25 * atr,
        float(close.iloc[-1]) + 1.25 * atr,
    )
    dates = pd.bdate_range(q.index[-1] + pd.Timedelta(days=1), periods=5)
    assert text == f"{dates[-1]:%d/%m}\n€{expected[-1]:.3f}"
    assert xy[0] == dates[-1]


def test_cycle_projection_labels_only_the_terminal_target(tmp_path, monkeypatch):
    _quiet_branding(monkeypatch, projections)
    annotations = _capture_annotations(monkeypatch)
    output = tmp_path / "cycle.png"

    projections._plot_cycle(_daily_frame(), "TEST", str(output))

    assert output.is_file() and output.stat().st_size > 1000
    assert len(annotations) == 1
    text, xy = annotations[0]
    assert text.startswith(f"{xy[0]:%d/%m}\n€")
    assert len(text.split("€")[-1].split(".")[-1]) == 3
    assert isinstance(xy[0], pd.Timestamp)


def test_fractal_projection_labels_only_its_last_projected_point(tmp_path, monkeypatch):
    _quiet_branding(monkeypatch, fractal_scanner)
    annotations = _capture_annotations(monkeypatch)
    frame = _daily_frame()
    match = {
        "source_start": 5,
        "source_end": 29,
        "forward": 12,
        "target_return": 0.035,
    }
    target = float(frame.Close.iloc[-1]) * (1 + match["target_return"])
    output = tmp_path / "fractal.png"

    fractal_scanner._chart("TEST", frame, match, target, 0.81, str(output))

    assert output.is_file() and output.stat().st_size > 1000
    assert len(annotations) == 1
    text, xy = annotations[0]
    assert text == f"Target {target:.3f}"
    assert xy[0] == len(frame.Close.tail(25)) - 1 + match["forward"]
    assert np.isclose(xy[1], target)


def test_top_projection_labels_target_only_at_the_last_date(tmp_path, monkeypatch):
    monkeypatch.setattr(top_scanner, "add_project_logo", lambda *args, **kwargs: None)
    annotations = _capture_annotations(monkeypatch)
    frame = _daily_frame()
    target = 28.765
    output = tmp_path / "top-board.png"
    item = {
        "symbol": "TEST",
        "side": "LONG",
        "score": 82,
        "volume_confirmation": {},
    }
    levels = {
        "frame": frame,
        "eta": 4,
        "price": float(frame.Close.iloc[-1]),
        "target": target,
        "stop": float(frame.Close.iloc[-1]) - 1.0,
        "kind": "ATR",
    }

    top_scanner._chart([(item, levels)], str(output))

    assert output.is_file() and output.stat().st_size > 1000
    assert len(annotations) == 1
    text, xy = annotations[0]
    future = pd.bdate_range(frame.index[-1], periods=levels["eta"] + 1)[1:]
    assert text == f"TARGET {target:.3f}\n{future[-1]:%d/%m} · ~{levels['eta']} sedute"
    assert xy[0] == future[-1]
