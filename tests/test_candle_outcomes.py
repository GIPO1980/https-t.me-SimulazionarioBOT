import pytest
from candle_outcomes import CandleOutcomePolicy, evaluate_candle_outcome

MANIFEST="b"*64
def event(side="LONG"):
    return {"event_id":"evt-1","direction":side,"reference_close":100.0,"bar_close_time":"2026-12-01T10:00:00Z"}
def bar(minute,high,low,close,op=100):
    return {"bar_close_time":f"2026-12-01T10:{minute:02d}:00Z","open":op,"high":high,"low":low,"close":close,"closed":True}
def evaluate(e,bars,policy=None,at="2026-12-01T12:00:00Z"):
    return evaluate_candle_outcome(e,bars,policy=policy or CandleOutcomePolicy(horizon_bars=2,target_pct=1.0,stop_pct=0.75),
        evaluated_at=at,source="HISTORICAL_ARCHIVE_CERTIFIED",source_manifest_sha256=MANIFEST)

def test_target_first_is_scoring_eligible_and_stops_replay_at_first_touch():
    r=evaluate(event(),[bar(15,102,99.5,101),bar(30,102,98,100)])
    assert r["status"]=="TARGET_FIRST"
    assert r["bars_used"]==1
    assert r["horizon_end"]=="2026-12-01T10:15:00+00:00"
    assert r["scoring_eligible"] is True

def test_stop_first_is_a_contradiction_for_long():
    r=evaluate(event(),[bar(15,100,98,99)])
    assert r["status"]=="STOP_FIRST"

def test_short_target_and_stop_are_directionally_inverted():
    r=evaluate(event("SHORT"),[bar(15,100.1,98.5,99)])
    assert r["status"]=="TARGET_FIRST"

def test_same_bar_target_and_stop_is_ambiguous_not_win_or_loss():
    r=evaluate(event(),[bar(15,102,98,100)])
    assert r["status"]=="AMBIGUOUS_SAME_BAR"
    assert r["scoring_eligible"] is False

def test_incomplete_horizon_stays_pending():
    r=evaluate(event(),[bar(15,100.2,99.9,100.05)])
    assert r["status"]=="PENDING"

def test_full_horizon_inside_neutral_band_is_not_scored():
    r=evaluate(event(),[bar(15,100.2,99.9,100.05),bar(30,100.2,99.9,100.02)],
              CandleOutcomePolicy(horizon_bars=2,target_pct=1.0,stop_pct=0.75,neutral_band_pct=0.1))
    assert r["status"]=="HORIZON_NEUTRAL"
    assert r["scoring_eligible"] is False

def test_neutral_candle_pattern_is_not_evaluable():
    r=evaluate(event("NEUTRAL"),[])
    assert r["status"]=="NOT_EVALUABLE"

def test_rejects_unordered_or_pre_event_bars():
    with pytest.raises(ValueError,match="strictly_ordered"):
        evaluate(event(),[bar(30,101,99,100),bar(15,101,99,100)])
    with pytest.raises(ValueError,match="strictly_ordered"):
        evaluate(event(),[{"bar_close_time":"2026-12-01T09:59:00Z","open":100,"high":101,"low":99,"close":100,"closed":True}])

def test_rejects_forming_or_invalid_ohlc():
    forming=bar(15,101,99,100);forming["closed"]=False
    with pytest.raises(ValueError,match="forming_bar"):evaluate(event(),[forming])
    bad=bar(15,98,99,100)
    with pytest.raises(ValueError,match="invalid_future_ohlc"):evaluate(event(),[bad])

def test_rejects_unapproved_source_and_early_evaluation():
    with pytest.raises(ValueError,match="certified_source"):
        evaluate_candle_outcome(event(),[],policy=CandleOutcomePolicy(horizon_bars=2,target_pct=1.0,stop_pct=0.75),evaluated_at="2026-12-01T12:00:00Z",
            source="YAHOO",source_manifest_sha256=MANIFEST)
    with pytest.raises(ValueError,match="future_bar_after_evaluated_at"):
        evaluate(event(),[bar(15,102,99,101)],at="2026-12-01T10:10:00Z")

def test_policy_is_frozen_into_outcome_identity():
    a=evaluate(event(),[bar(15,102,99,101)])
    b=evaluate(event(),[bar(15,102,99,101)],CandleOutcomePolicy(horizon_bars=3,target_pct=1.0,stop_pct=0.75))
    assert a["outcome_id"]!=b["outcome_id"]
def test_outcome_has_shared_class_without_rewriting_raw_status():
    confirmed=evaluate(event(),[bar(15,102,99.5,101)])
    contradicted=evaluate(event(),[bar(15,100,98,99)])
    assert confirmed["status"]=="TARGET_FIRST"
    assert confirmed["outcome_class"]=="CONFIRMATION"
    assert contradicted["status"]=="STOP_FIRST"
    assert contradicted["outcome_class"]=="CONTRADICTION"
    assert confirmed["outcome_taxonomy_version"]=="1.0.0"
