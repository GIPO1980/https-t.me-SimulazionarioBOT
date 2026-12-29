import pandas as pd

from mrc_top import reconcile


def _candidate(symbol, score, families=("direction", "trend"), conflicts=()):
    return {
        "symbol": symbol,
        "side": "LONG",
        "score": score,
        "families": set(families),
        "independent_confirmations": len(set(families)),
        "conflicts": list(conflicts),
        "15m_confirmation": [{"source": "direction", "side": "LONG"}],
    }


def test_shadow_reuses_candidates_without_loading_history():
    result = reconcile([
        _candidate("AAA", 80),
        _candidate("BBB", 90, conflicts=("candle: opposta",)),
    ])
    assert result["mode"] == "SHADOW"
    assert result["input_count"] == 2
    assert result["shortlist"][0]["symbol"] == "BBB"
    assert result["history_queries"] == 0
    assert all(x["historical_status"] == "NOT_QUERIED" for x in result["shortlist"])


def test_history_is_requested_only_for_bounded_shortlist_and_summarized():
    calls = []

    def loader(symbol, timeframe, start, end):
        calls.append((symbol, timeframe, start, end))
        index = pd.date_range("2026-12-01", periods=3, freq="15min", tz="UTC")
        frame = pd.DataFrame({"Close": [1.0, 2.0, 3.0]}, index=index)
        frame.attrs["source"] = "test archive"
        return frame

    candidates = [_candidate(f"T{i:02d}", 100 - i) for i in range(12)]
    result = reconcile(candidates, limit=5, history_loader=loader,
                       history_limit=2, history_frames=("15m", "1h"))
    assert len(calls) == 4
    assert {symbol for symbol, _, _, _ in calls} == {"T00", "T01"}
    assert result["history_queries"] == 4
    assert result["historical_candidates"] == 2
    summary = result["shortlist"][0]["history"]["15m"]
    assert summary["rows"] == 3
    assert summary["source"] == "test archive"
    assert "frame" not in result["shortlist"][0]


def test_missing_history_is_unavailable_not_a_negative_signal():
    result = reconcile([_candidate("AAA", 80)],
                       history_loader=lambda symbol, timeframe, start, end: None)
    row = result["shortlist"][0]
    assert row["historical_status"] == "UNAVAILABLE"
    assert row["history"]["15m"]["status"] == "UNAVAILABLE"


def test_mrc_deduplicates_shared_universe_membership_but_keeps_distinct_listings():
    result = reconcile([
        {**_candidate("ABC", 90), "venue": "XMIL", "memberships": ["FTSE_MIB"]},
        {**_candidate("ABC", 80), "venue": "XMIL", "memberships": ["FINECO_FIXLEV"]},
        {**_candidate("ABC", 85), "venue": "XNYS", "memberships": ["ADR"]},
    ])
    assert result["input_count"] == 2
    assert {row["series_id"] for row in result["shortlist"]} == {
        "XMIL:ABC", "XNYS:ABC"
    }


def test_invalid_or_duplicate_candidates_are_ignored():
    result = reconcile([
        _candidate("AAA", 80),
        _candidate("AAA", 70),
        {"symbol": "NO_SIDE", "score": 99},
        {"symbol": "BAD", "side": "NEUTRAL", "score": 99},
    ])
    assert result["input_count"] == 1
    assert result["shortlist"][0]["symbol"] == "AAA"


def test_clr_lineage_is_shadow_only_and_does_not_change_operational_ranking():
    candidates = [_candidate("AAA.MI", 70), _candidate("BBB.MI", 90)]
    baseline = reconcile(candidates)
    calls = []

    def lineage_reader(series_ids, **kwargs):
        calls.append((series_ids, kwargs))
        return {
            "view": "LINEAGE_CONTEXT",
            "series_ids": series_ids,
            "events": [{
                "event_id": "event-1",
                "status": "RUMOR",
                "active": False,
                "affected_series_ids": ["XMIL:AAA.MI"],
            }],
        }

    shadow = reconcile(candidates, lineage_reader=lineage_reader)
    assert len(calls) == 1
    assert shadow["lineage_queries"] == 1
    assert [x["symbol"] for x in shadow["shortlist"]] == [x["symbol"] for x in baseline["shortlist"]]
    assert [x["score"] for x in shadow["shortlist"]] == [x["score"] for x in baseline["shortlist"]]
    assert shadow["shortlist"][1]["lineage_shadow"]["events"][0]["status"] == "RUMOR"
    assert shadow["shortlist"][0]["lineage_shadow"]["events"] == []
