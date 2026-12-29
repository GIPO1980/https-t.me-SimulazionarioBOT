import pandas as pd
import pytest

from candle_engine import CandleConfig, CandleDataError, detect_candles


def _frame(rows, start="2026-01-05T09:30:00Z", freq="1min"):
    index = pd.date_range(start, periods=len(rows), freq=freq)
    return pd.DataFrame(rows, index=index, columns=["Open", "High", "Low", "Close", "Volume"])


def _trend_rows(direction="down", count=20):
    rows = []
    price = 100.0
    for i in range(count):
        nxt = price - .5 if direction == "down" else price + .5
        rows.append([price, max(price, nxt) + .1, min(price, nxt) - .1, nxt, 1000 + i])
        price = nxt
    return rows


def test_detector_excludes_forming_last_bar_and_reports_closed_bar_time():
    rows = _trend_rows("down", 20)
    rows.append([90, 92, 89, 91.8, 2000])
    frame = _frame(rows)
    result = detect_candles(frame, timeframe="1min", as_of=frame.index[-1] + pd.Timedelta(seconds=59))
    assert result["series"]["bars_closed"] == 20
    assert result["series"]["forming_bars_excluded"] == 1
    assert result["series"]["last_bar_open"] == frame.index[-2].isoformat()
    assert result["lookahead_used"] is False


def test_detector_uses_closed_last_bar_and_reports_all_matches():
    rows = _trend_rows("down", 20)
    rows.append([90, 92, 89, 91.8, 2000])
    frame = _frame(rows)
    result = detect_candles(frame, timeframe="1min", as_of=frame.index[-1] + pd.Timedelta(minutes=1))
    assert result["series"]["bars_closed"] == 21
    assert result["status"] in {"OBSERVED", "NO_PATTERN"}
    assert all(event["status"] == "OBSERVED" for event in result["events"])
    assert all(event["confirmation_status"] == "PENDING" for event in result["events"])


def test_doji_is_neutral_not_directional():
    rows = _trend_rows("up", 20)
    price = rows[-1][3]
    rows.append([price, price + .5, price - .5, price + .01, 1000])
    result = detect_candles(_frame(rows), timeframe="1min",
                            as_of=pd.Timestamp("2026-01-05T14:45:00Z"))
    assert any(e["event_code"] == "DOJI" and e["direction"] == "NEUTRAL" for e in result["events"])


def test_duplicate_timestamps_are_rejected_not_silently_deduplicated():
    frame = _frame(_trend_rows("up", 20))
    frame = pd.concat([frame, frame.iloc[[-1]]])
    with pytest.raises(CandleDataError, match="duplicate_bar_timestamps"):
        detect_candles(frame, timeframe="1min", as_of="2026-01-05T14:45:00Z")


def test_unordered_timestamps_are_rejected():
    frame = _frame(_trend_rows("up", 20)).iloc[::-1]
    with pytest.raises(CandleDataError, match="unordered_bar_timestamps"):
        detect_candles(frame, timeframe="1min", as_of="2026-01-05T14:45:00Z")


@pytest.mark.parametrize("mutate,code", [
    (lambda x: x.assign(High=x["Low"] - 1), "high_below_ohlc"),
    (lambda x: x.assign(Low=x["High"] + 1), "low_above_ohlc"),
    (lambda x: x.assign(Close=float("nan")), "non_finite_ohlc"),
    (lambda x: x.assign(Volume=-1), "invalid_volume"),
])
def test_invalid_ohlcv_is_rejected(mutate, code):
    frame = mutate(_frame(_trend_rows("up", 20)))
    with pytest.raises(CandleDataError, match=code):
        detect_candles(frame, timeframe="1min", as_of="2026-01-05T14:45:00Z")


def test_timezone_naive_index_is_rejected():
    frame = _frame(_trend_rows("up", 20))
    frame.index = frame.index.tz_localize(None)
    with pytest.raises(CandleDataError, match="timezone_aware_index_required"):
        detect_candles(frame, timeframe="1min", as_of="2026-01-05T14:45:00Z")


def test_candle_operational_timeframe_is_one_minute():
    rows = _trend_rows("down", 20)
    rows.append([90, 92, 89, 91.8, 2000])
    frame = _frame(rows)
    outputs = {}
    for tf in ("1min",):
        # The input is intentionally supplied as a separate sample for each timeframe.
        outputs[tf] = detect_candles(frame, timeframe=tf,
                                     as_of=frame.index[-1] + pd.Timedelta(days=2))
    assert set(outputs) == {"1min"}
    assert all(out["series"]["timeframe"] == tf for tf, out in outputs.items())


def test_volume_is_context_and_missing_volume_does_not_invent_zero():
    frame = _frame(_trend_rows("down", 20)).drop(columns=["Volume"])
    result = detect_candles(frame, timeframe="1min", as_of="2026-01-05T14:30:00Z")
    assert result["events"] == []
    assert result["series"]["volume_available"] is False


def test_config_is_explicit_and_versioned_in_each_result():
    frame = _frame(_trend_rows("up", 20))
    config = CandleConfig(min_history=15, trend_lookback=4)
    result = detect_candles(frame, timeframe="1min", as_of="2026-01-05T14:30:00Z", config=config)
    assert result["engine_version"] == "1.0.0"
    assert result["config"]["min_history"] == 15


def test_minimum_history_configuration_is_enforced():
    frame = _frame(_trend_rows("up", 10))
    with pytest.raises(CandleDataError, match="insufficient_history_for_config"):
        detect_candles(frame, timeframe="1min", as_of="2026-01-05T12:00:00Z",
                       config=CandleConfig(min_history=20))


def test_invalid_history_configuration_is_rejected():
    frame = _frame(_trend_rows("up", 20))
    with pytest.raises(CandleDataError, match="invalid_config_history"):
        detect_candles(frame, timeframe="1min", as_of="2026-01-05T14:30:00Z",
                       config=CandleConfig(min_history=1))


def test_bullish_engulfing_is_reported_as_observation_not_trade_signal():
    rows = _trend_rows("down", 20)
    previous_close = rows[-1][3]
    rows.append([previous_close + .4, previous_close + .5,
                 previous_close - .3, previous_close - .2, 900])
    rows.append([previous_close - .3, previous_close + .6,
                 previous_close - .5, previous_close + .5, 1800])
    frame = _frame(rows)
    result = detect_candles(frame, timeframe="1min",
                            as_of=frame.index[-1] + pd.Timedelta(minutes=1))
    engulf = [event for event in result["events"] if event["event_code"] == "BULL_ENGULFING"]
    assert len(engulf) == 1
    assert engulf[0]["direction"] == "LONG"
    assert engulf[0]["status"] == "OBSERVED"
    assert engulf[0]["confirmation_status"] == "PENDING"


def test_hammer_shape_is_contextualised_by_preceding_downtrend():
    rows = _trend_rows("down", 20)
    previous_close = rows[-1][3]
    rows.append([previous_close - .2, previous_close + .1,
                 previous_close - 1.4, previous_close, 1500])
    frame = _frame(rows)
    result = detect_candles(frame, timeframe="1min",
                            as_of=frame.index[-1] + pd.Timedelta(minutes=1))
    assert any(event["event_code"] == "HAMMER" and event["direction"] == "LONG"
               for event in result["events"])


def test_future_rows_do_not_change_detection_for_an_earlier_as_of():
    rows = _trend_rows("down", 20)
    previous_close = rows[-1][3]
    rows.append([previous_close - .2, previous_close + .1,
                 previous_close - 1.4, previous_close, 1500])
    frame = _frame(rows)
    earlier_as_of = frame.index[-1]  # last bar is not yet closed at this instant
    before = detect_candles(frame, timeframe="1min", as_of=earlier_as_of)
    after = detect_candles(frame, timeframe="1min",
                           as_of=frame.index[-1] + pd.Timedelta(minutes=1))
    assert before["series"]["bars_closed"] == 20
    assert all(event["bar_end"] != frame.index[-1].isoformat() for event in before["events"])
    assert after["series"]["bars_closed"] == 21

def test_tweezer_tolerance_uses_prior_bar_atr_not_current_range():
    rows = _trend_rows("down", 20)
    previous_close = rows[-1][3]
    rows.append([previous_close + .3, previous_close + .4, previous_close - .2, previous_close - .1, 1000])
    rows.append([previous_close - .05, previous_close + .3, previous_close - .19, previous_close + .2, 1400])
    frame = _frame(rows)
    result = detect_candles(frame, timeframe="1min",
                            as_of=frame.index[-1] + pd.Timedelta(minutes=1))
    assert "tweezer_tolerance_atr" in result["config"]
    assert any(event["event_code"] == "TWEEZER_BOTTOM" for event in result["events"])



def test_detect_candles_finds_pattern_from_prior_session_not_only_latest_bar():
    rows = _trend_rows("down", 20)
    previous_close = rows[-1][3]
    rows.append([previous_close + .4, previous_close + .5,
                 previous_close - .3, previous_close - .2, 900])
    rows.append([previous_close - .3, previous_close + .6,
                 previous_close - .5, previous_close + .5, 1800])
    pattern_position = len(rows) - 1
    price = rows[-1][3]
    for _ in range(3):
        rows.append([price, price + .2, price - .2, price + .05, 1000])
        price += .05
    frame = _frame(rows)
    result = detect_candles(
        frame, timeframe="1min",
        as_of=frame.index[-1] + pd.Timedelta(minutes=1),
    )
    engulfing = [
        event for event in result["events"]
        if event["event_code"] == "BULL_ENGULFING"
    ]
    assert engulfing
    assert engulfing[0]["bar_end"] == frame.index[pattern_position].isoformat()
    assert result["series"]["bars_scanned_for_patterns"] > 1
    assert result["lookahead_used"] is False
