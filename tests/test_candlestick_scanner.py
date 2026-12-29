import numpy as np
import pandas as pd


def _bars():
    close = np.linspace(8.0, 9.0, 20).tolist() + [8.7, 9.2]
    op = np.linspace(7.9, 8.9, 20).tolist() + [9.0, 8.6]
    hi = [max(a, b) + .08 for a, b in zip(op, close)]
    lo = [min(a, b) - .08 for a, b in zip(op, close)]
    op[-2], close[-2], hi[-2], lo[-2] = 9.0, 8.6, 9.1, 8.5
    op[-1], close[-1], hi[-1], lo[-1] = 8.55, 9.2, 9.3, 8.5
    return pd.DataFrame({"Open":op,"High":hi,"Low":lo,"Close":close,"Volume":[1000]*22})


def test_bullish_engulfing_is_identified_with_context():
    result = _pattern(_bars())
    assert result and result["side"] == "LONG"
    assert "Engulfing" in result["name"]
    assert result["pattern_version"] == "3.0"


def test_overlapping_engulfing_and_marubozu_are_kept_as_parallel_scenarios():
    result = _pattern(_bars())
    assert result and result["name"] == "Bullish Engulfing"
    assert result["side"] == "LONG"
    alternatives = result.get("alternatives", [])
    assert any(item["name"] == "Marubozu rialzista" and item["side"] == "LONG"
               for item in alternatives)


def test_formatter_shows_parallel_alternative_pattern():
    item={"symbol":"TEST.MI","side":"LONG","evidence_score":80,"evidence_label":"CONFERME FORTI",
      "price":10.0,"entry":10.2,"target":10.6,"stop":10.0,"target_pct":.06,"rr":2.0,
      "agree":["4h","60m","15m"],"patterns":{"4h":{
        "name":"Bullish Engulfing","meaning":"corpo inglobante","volume_ratio":1.4,
        "alternatives":[{"name":"Marubozu rialzista","side":"LONG",
          "reason":"la candela finale soddisfa anche i criteri geometrici del Marubozu"}]}},
      "lead_tf":"4h","plain":"Attivazione oltre 10.200."}
    report=format_candles([item])
    assert "Pattern osservato: Bullish Engulfing" in report
    assert "Scenario alternativo: Marubozu rialzista (LONG)" in report


def test_empty_report_explains_strict_filters_and_stale_data():
    report = format_candles([])
    assert "4h/60m" in report
    assert "0,8%" in report
    assert "2 ore" in report
    assert "stale" in report.lower()


def test_formatter_does_not_call_evidence_score_a_win_probability():
    item={"symbol":"TEST.MI","side":"LONG","evidence_score":80,"evidence_label":"CONFERME FORTI",
      "price":10.0,"entry":10.2,"target":10.6,"stop":10.0,"target_pct":.06,"rr":2.0,
      "agree":["4h","60m","15m"],"patterns":{"4h":{"name":"Hammer","meaning":"rifiuto","volume_ratio":1.4}},
      "lead_tf":"4h","plain":"Attivazione oltre 10.200."}
    report = format_candles([item])
    assert "80/100" in report
    assert "NON probabilità statistica" in report
    assert "QUALITÀ EURISTICA" not in report
    assert "Pattern osservato" in report


def test_scanner_promotes_only_when_major_frames_and_evidence_agree(monkeypatch):
    from io import StringIO

    monkeypatch.setattr(scanner, "FRAMES", (("4h", "60d", "1h"), ("60m", "60d", "60m"),
        ("15m", "30d", "15m"), ("5m", "5d", "5m")))
    monkeypatch.setattr(scanner, "open", lambda *a, **k: StringIO(
        "watchlist_it: [TEST.MI]\nwatchlist_us: []\n"), raising=False)

    def fake_get(symbol, period, interval):
        frame = _bars()
        frame["Close"] = np.linspace(9.0, 10.0, len(frame))
        frame.attrs.update(age_min=1, stamp="2026-11-27 14:00 UTC")
        return frame

    def fake_pattern(frame):
        return {"side":"LONG","name":"Engulfing rialzista","meaning":"corpo inglobante",
                "high":10.1,"low":9.9,"close":10.0,"body_pct":80,
                "trend_side":"LONG","ema20":9.8,"volume_ratio":1.4}

    monkeypatch.setattr(scanner, "_get", fake_get)
    monkeypatch.setattr(scanner, "_pattern", fake_pattern)
    monkeypatch.setattr(scanner, "_make_png", lambda item: None)

    items = scanner.scan_candles(5)
    assert len(items) == 1
    assert items[0]["symbol"] == "TEST.MI"
    assert items[0]["side"] == "LONG"
    assert items[0]["evidence_score"] >= 65
    assert items[0]["evidence"]["promoted"] is True


def test_scanner_rejects_stale_data(monkeypatch):
    stale = pd.DataFrame({"Open":[1]*22,"High":[1.1]*22,"Low":[.9]*22,"Close":[1]*22},
        index=pd.date_range("2020-01-01",periods=22,freq="min",tz="UTC"))
    monkeypatch.setattr(scanner.market_data_hub, "history", lambda *a, **k: stale)
    frame = scanner._get("TEST","1d","1m")
    assert frame is not None
    assert frame.attrs["age_min"] > scanner.FRESH_MINUTES["1m"]



def test_scanner_uses_explicit_universe_and_only_fetches_major_frames_for_rejected_symbols(monkeypatch):
    monkeypatch.setattr(scanner, "FRAMES", (
        ("4h", "60d", "1h"), ("60m", "60d", "60m"),
        ("15m", "30d", "15m"), ("5m", "5d", "5m"), ("1m", "5d", "1m"),
    ))
    seen = []
    monkeypatch.setattr(scanner, "_get",
                        lambda symbol, period, interval: (seen.append((symbol, interval)) or None))
    result = scanner.scan_candles(5, generate_charts=False, include_chart_data=False,
                                  symbols=["AAA", "BBB", "AAA"])
    assert result == []
    assert seen == [("AAA", "1h"), ("AAA", "60m"),
                    ("BBB", "1h"), ("BBB", "60m")]


def test_scanner_skips_lower_timeframes_when_major_frames_disagree(monkeypatch):
    monkeypatch.setattr(scanner, "FRAMES", (
        ("4h", "60d", "1h"), ("60m", "60d", "60m"),
        ("15m", "30d", "15m"), ("5m", "5d", "5m"), ("1m", "5d", "1m"),
    ))
    seen = []

    def fake_get(symbol, period, interval):
        seen.append(interval)
        frame = _bars()
        frame.attrs.update(age_min=1, interval=interval)
        return frame

    monkeypatch.setattr(scanner, "_get", fake_get)
    monkeypatch.setattr(scanner, "_pattern", lambda frame: None)
    monkeypatch.setattr(scanner, "_trend_side",
                        lambda frame: "LONG" if frame.attrs["interval"] == "1h" else "SHORT")
    result = scanner.scan_candles(5, generate_charts=False, include_chart_data=False,
                                  symbols=["AAA"])
    assert result == []
    assert seen == ["1h", "60m"]


def test_candles_png_embeds_official_brand_asset():
    import os
    item = {
        "symbol":"TEST.MI","side":"LONG","entry":10.2,"stop":9.8,"target":11.0,
        "price":10.0,"evidence_score":85,"evidence_label":"CONFERME FORTI",
        "lead_tf":"4h","patterns":{"4h":{"name":"Hammer","low":9.7,"high":10.1}},
        "plain":"Conferme multi-timeframe e volume relativo presenti.",
        "chart_data":_bars(),
    }
    path = scanner._make_png(item)
    try:
        assert os.path.exists(path)
        assert os.path.getsize(path) > 10000
    finally:
        if os.path.exists(path):
            os.remove(path)
