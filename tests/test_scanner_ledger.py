import json
import pytest
from scanner_ledger import (
    LedgerError, append_events, append_manifest, append_outcomes, build_statistics, make_event,
    read_verified, refresh_statistics, scanner_paths,
)

def event(**kw):
    base = dict(
        scanner_id="CANDLE",
        listing={"listing_id":"STLAM|XMIL","ticker":"STLAM","mic":"XMIL","currency":"EUR","isin":"NL00150001Q9"},
        timeframe="15m", bar_close_time="2026-12-01T10:15:00Z", event_code="HAMMER",
        direction="LONG", scanner_version="1.0.0", config={"min_history":20},
        details={"volume_ratio":1.4}, data_manifest_sha256="a"*64,
    )
    base.update(kw)
    return make_event(**base)

def outcome(e, status="TARGET_FIRST", suffix="a"):
    return {
        "outcome_id":suffix*64, "event_id":e["event_id"], "status":status,
        "evaluated_at":"2026-12-01T12:00:00Z", "horizon_end":"2026-12-01T11:00:00Z",
        "source":"HISTORICAL_ARCHIVE_CERTIFIED", "source_manifest_sha256":"b"*64,
    }

def test_per_scanner_paths_are_isolated(tmp_path):
    a=scanner_paths(tmp_path,"CANDLE"); b=scanner_paths(tmp_path,"GAP")
    assert a["events_file"] != b["events_file"]
    assert a["stats_latest"].parent.name == "stats"

def test_event_identity_includes_listing_timeframe_pattern_version_and_config():
    a=event()
    assert event(scanner_version="1.0.1")["event_id"] != a["event_id"]
    assert event(config={"min_history":21})["event_id"] != a["event_id"]
    assert event()["event_id"] == a["event_id"]

def test_listing_identity_requires_mic_and_currency_without_listing_id():
    with pytest.raises(LedgerError, match="listing_identity_incomplete"):
        event(listing={"ticker":"STLAM"})

def test_append_only_idempotent_and_hash_chain_verified(tmp_path):
    e=event()
    assert append_events(tmp_path,"CANDLE",[e]) == 1
    assert append_events(tmp_path,"CANDLE",[e]) == 0
    p=scanner_paths(tmp_path,"CANDLE")["events_file"]
    assert read_verified(p)[0]["event_id"] == e["event_id"]
    with p.open("a") as f:
        f.write('{"corrupt":true}\n')
    with pytest.raises(LedgerError):
        read_verified(p)

def test_conflicting_rewrite_of_existing_event_is_rejected(tmp_path):
    e=event(); append_events(tmp_path,"CANDLE",[e])
    with pytest.raises(LedgerError, match="immutable_record_conflict"):
        append_events(tmp_path,"CANDLE",[dict(e,details={"different":True})])

def test_outcome_requires_existing_event_and_is_append_only(tmp_path):
    e=event()
    with pytest.raises(LedgerError, match="orphan_outcome"):
        append_outcomes(tmp_path,"CANDLE",[outcome(e)])
    append_events(tmp_path,"CANDLE",[e])
    assert append_outcomes(tmp_path,"CANDLE",[outcome(e)]) == 1
    assert append_outcomes(tmp_path,"CANDLE",[outcome(e)]) == 0
    assert len(read_verified(scanner_paths(tmp_path,"CANDLE")["outcomes_file"])) == 1

def test_scoring_outcomes_require_certified_provenance(tmp_path):
    e=event(); append_events(tmp_path,"CANDLE",[e])
    bad=outcome(e); bad["source"]="YAHOO"
    with pytest.raises(LedgerError, match="certified_source"):
        append_outcomes(tmp_path,"CANDLE",[bad])

def test_stats_exclude_neutral_and_ambiguous_from_directional_denominator():
    events=[event(),event(event_code="DOJI",direction="NEUTRAL"),
            event(event_code="STAR",bar_close_time="2026-12-01T10:30:00Z")]
    outs=[outcome(events[0],"TARGET_FIRST","a"),outcome(events[1],"NOT_EVALUABLE","b"),
          outcome(events[2],"AMBIGUOUS_SAME_BAR","c")]
    report=build_statistics(events,outs,minimum_sample=2)
    assert report["overall"]["matured_directional_denominator"] == 1
    assert report["overall"]["confirmed"] == 1
    assert report["overall"]["not_evaluable"] == 1
    assert report["overall"]["ambiguous"] == 1
    assert report["overall"]["statistically_informative"] is False
    assert report["by_pattern"]["HAMMER"]["confirmation_wilson_95_pct"] is not None

def test_stats_segment_by_timeframe_listing_and_engine_version():
    e1=event()
    e2=event(timeframe="1h",bar_close_time="2026-12-01T11:00:00Z",scanner_version="2.0")
    report=build_statistics([e1,e2],[outcome(e1,"TARGET_FIRST","a"),outcome(e2,"STOP_FIRST","b")])
    assert set(report["by_timeframe"]) == {"15m","1h"}
    assert set(report["by_scanner_version"]) == {"1.0.0","2.0"}
    assert report["by_listing"]["STLAM|XMIL"]["matured_directional_denominator"] == 2

def test_refresh_writes_stats_snapshots(tmp_path):
    e=event(); append_events(tmp_path,"CANDLE",[e]); append_outcomes(tmp_path,"CANDLE",[outcome(e)])
    refresh_statistics(tmp_path,"CANDLE")
    paths=scanner_paths(tmp_path,"CANDLE")
    assert json.loads(paths["stats_latest"].read_text())["overall"]["confirmed"] == 1
    assert len(read_verified(paths["stats_file"])) == 1

def test_manifest_records_are_append_only_and_hash_verified(tmp_path):
    row={"source":"HISTORICAL_ARCHIVE_CERTIFIED","manifest_sha256":"c"*64,"metadata":{"bars":100}}
    assert append_manifest(tmp_path,"CANDLE",row)==1
    assert append_manifest(tmp_path,"CANDLE",row)==0
    p=scanner_paths(tmp_path,"CANDLE")["manifests"]/"manifests.jsonl"
    assert read_verified(p)[0]["source"]=="HISTORICAL_ARCHIVE_CERTIFIED"

def test_outcome_state_can_mature_once_but_cannot_be_reversed(tmp_path):
    e=event(); append_events(tmp_path,"CANDLE",[e])
    pending=outcome(e,"PENDING","d")
    mature=outcome(e,"TARGET_FIRST","e")
    assert append_outcomes(tmp_path,"CANDLE",[pending]) == 1
    assert append_outcomes(tmp_path,"CANDLE",[mature]) == 1
    with pytest.raises(LedgerError,match="terminal_outcome_cannot_be_revised"):
        append_outcomes(tmp_path,"CANDLE",[outcome(e,"STOP_FIRST","f")])

def test_equity_listing_requires_isin():
    with pytest.raises(LedgerError,match="equity_listing_requires_ticker_mic_currency_isin"):
        event(listing={"listing_id":"AAA|XMIL","ticker":"AAA","mic":"XMIL","currency":"EUR","instrument_class":"EQUITY"})

def test_index_listing_uses_market_and_tv_symbol_without_isin():
    row=event(listing={"listing_id":"SPX|TVC","ticker":"SPX","instrument_class":"INDEX",
        "market":"TVC","provider":"TRADINGVIEW","tradingview_symbol":"SP:SPX"})
    assert row["instrument_class"] == "INDEX"
    assert row["isin"] == ""

def test_commodity_series_must_distinguish_cash_from_continuous_future():
    listing={"listing_id":"GOLD|COMEX","ticker":"GOLD","instrument_class":"COMMODITY",
        "market":"COMEX","provider":"TRADINGVIEW","tradingview_symbol":"COMEX:GC1!"}
    with pytest.raises(LedgerError,match="future_cash_kind_must_be_explicit"):
        event(listing=listing)
    listing["instrument_kind"]="CONTINUOUS_FUTURE"
    assert event(listing=listing)["instrument_kind"] == "CONTINUOUS_FUTURE"
def test_statistics_group_by_shared_outcome_class_and_diagnostic_detail():
    e1=event()
    e2=event(event_code="ENGULFING",bar_close_time="2026-12-01T10:30:00Z")
    first=outcome(e1,"TARGET_FIRST","a")
    second=outcome(e2,"STOP_FIRST","b")
    second["outcome_detail"]="FALSE_BREAKOUT"
    report=build_statistics([e1,e2],[first,second])
    assert report["by_outcome_class"]["CONFIRMATION"]["detected"]==1
    assert report["by_outcome_class"]["CONTRADICTION"]["detected"]==1
    assert report["by_outcome_detail"]["FALSE_BREAKOUT"]["contradicted"]==1
    assert report["by_outcome_detail"]["UNSPECIFIED"]["confirmed"]==1
def test_statistics_keep_distinct_outcome_policies_in_separate_cohorts():
    e1=event()
    e2=event(event_code="ENGULFING",bar_close_time="2026-12-01T10:30:00Z")
    first=outcome(e1,"TARGET_FIRST","a")
    second=outcome(e2,"STOP_FIRST","b")
    first["policy"]={"horizon_bars":4,"target_pct":1.0,"stop_pct":0.75}
    second["policy"]={"horizon_bars":8,"target_pct":1.5,"stop_pct":1.0}
    report=build_statistics([e1,e2],[first,second])
    assert report["policy_cohort_count"] == 2
    assert report["overall"] is None
    cohorts=list(report["policy_cohorts"].values())
    assert {row["overall"]["confirmed"] + row["overall"]["contradicted"] for row in cohorts} == {1}
    assert {row["overall"]["detected"] for row in cohorts} == {1}


def test_same_event_can_be_evaluated_under_multiple_frozen_policies():
    e=event()
    first=outcome(e,"TARGET_FIRST","c")
    second=outcome(e,"STOP_FIRST","d")
    first["policy"]={"horizon_bars":4,"target_pct":1.0,"stop_pct":0.75}
    second["policy"]={"horizon_bars":8,"target_pct":1.5,"stop_pct":1.0}
    report=build_statistics([e],[first,second])
    assert report["policy_cohort_count"] == 2
    assert len(report["policy_cohorts"]) == 2
    assert report["overall"] is None
