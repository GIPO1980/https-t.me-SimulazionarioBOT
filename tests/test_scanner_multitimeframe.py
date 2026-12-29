import pytest

from scanner_multitimeframe import (
    MultiTimeframeError,
    MultiTimeframePolicy,
    build_h1_h4_comparison,
    build_timeframe_statistics,
    build_scanner_h1_h4_report,
    evaluate_and_record_timeframe_outcome,
    evaluate_timeframe_outcome,
    policy_cohort_id,
)

from scanner_ledger import append_events

MANIFEST = "a" * 64
SOURCE = "HISTORICAL_ARCHIVE_CERTIFIED"


def event(event_id="evt-1", direction="LONG"):
    return {
        "event_id": event_id,
        "timeframe": "15m",
        "bar_close_time": "2026-12-01T10:15:00Z",
        "direction": direction,
        "reference_close": 100.0,
    }


def bar(tf="1h", opened="2026-12-01T10:15:00Z",
        closed="2026-12-01T11:15:00Z", high=102, low=99.5,
        close=101, is_closed=True):
    return {
        "timeframe": tf,
        "bar_open_time": opened,
        "bar_close_time": closed,
        "open": 100,
        "high": high,
        "low": low,
        "close": close,
        "closed": is_closed,
    }


def evaluate(e, bars, policy, conditioning_outcome=None):
    return evaluate_timeframe_outcome(
        e, bars, policy=policy,
        evaluated_at="2026-12-15T00:00:00Z",
        source=SOURCE, source_manifest_sha256=MANIFEST,
        conditioning_outcome=conditioning_outcome,
    )


def test_h1_target_first_is_market_confirmation():
    result = evaluate(event(), [bar()], MultiTimeframePolicy("1h", 2, 1, 1))
    assert result["status"] == "TARGET_FIRST"
    assert result["outcome_class"] == "CONFIRMATION"
    assert result["validation_timeframe"] == "1h"
    assert result["scoring_eligible"] is True


def test_higher_timeframe_bar_overlapping_m15_event_is_rejected():
    overlapping = bar(opened="2026-12-01T10:00:00Z")
    with pytest.raises(MultiTimeframeError, match="overlaps_anchor"):
        evaluate(event(), [overlapping], MultiTimeframePolicy("1h", 1, 1, 1))


def test_forming_bar_is_rejected():
    with pytest.raises(MultiTimeframeError, match="forming_bar"):
        evaluate(event(), [bar(is_closed=False)], MultiTimeframePolicy("1h", 1, 1, 1))


def test_timeframe_mismatch_is_rejected():
    with pytest.raises(MultiTimeframeError, match="timeframe_mismatch"):
        evaluate(event(), [bar(tf="4h", closed="2026-12-01T14:15:00Z")],
                 MultiTimeframePolicy("1h", 1, 1, 1))


def test_same_bar_target_and_stop_is_ambiguous():
    result = evaluate(event(), [bar(high=102, low=98)],
                      MultiTimeframePolicy("1h", 1, 1, 1))
    assert result["status"] == "AMBIGUOUS_SAME_BAR"
    assert result["scoring_eligible"] is False


def test_short_target_and_stop_are_inverted():
    result = evaluate(event(direction="SHORT"),
                      [bar(high=100.5, low=98, close=99)],
                      MultiTimeframePolicy("1h", 1, 1, 1))
    assert result["status"] == "TARGET_FIRST"


def test_incomplete_horizon_remains_pending():
    result = evaluate(event(), [bar(high=100.5, low=99.5, close=100)],
                      MultiTimeframePolicy("1h", 2, 1, 1))
    assert result["status"] == "PENDING"
    assert result["scoring_eligible"] is False


def test_neutral_event_is_not_directionally_evaluable():
    result = evaluate(event(direction="NEUTRAL"), [],
                      MultiTimeframePolicy("4h", 1, 1, 1))
    assert result["status"] == "NOT_EVALUABLE"


def test_policy_cohort_changes_with_timeframe_and_thresholds():
    h1 = MultiTimeframePolicy("1h", 2, 1, 1)
    h4 = MultiTimeframePolicy("4h", 2, 1, 1)
    assert policy_cohort_id(h1) != policy_cohort_id(h4)
    assert policy_cohort_id(h1) != policy_cohort_id(MultiTimeframePolicy("1h", 2, 2, 1))


def test_h4_statistics_use_bars_strictly_after_h1_maturity():
    h1_policy = MultiTimeframePolicy("1h", 1, 1, 1)
    h4_policy = MultiTimeframePolicy("4h", 1, 2, 2)
    h4_seq_policy = MultiTimeframePolicy(
        "4h", 1, 2, 2, 0.0, "PRIOR_TIMEFRAME_CLOSE", "ANY_MATURED"
    )
    events = [event("e1"), event("e2"), event("e3")]
    h1_bars = [
        [bar(high=102, low=99.5, close=101.5)],
        [bar(high=100.5, low=98, close=99)],
        [bar(high=100.5, low=99.5, close=100.5)],
    ]
    h4_m15_bars = [
        [bar("4h", closed="2026-12-01T14:15:00Z", high=103, low=99, close=102.5)],
        [bar("4h", closed="2026-12-01T14:15:00Z", high=100.5, low=97, close=98)],
        [bar("4h", closed="2026-12-01T14:15:00Z", high=100.5, low=97, close=98)],
    ]
    h4_sequential_bars = [
        [bar("4h", opened="2026-12-01T11:15:00Z", closed="2026-12-01T15:15:00Z", high=104, low=100, close=103.8)],
        [bar("4h", opened="2026-12-01T11:15:00Z", closed="2026-12-01T15:15:00Z", high=100.5, low=97, close=98)],
        [bar("4h", opened="2026-12-01T11:15:00Z", closed="2026-12-01T15:15:00Z", high=103, low=99, close=102.5)],
    ]
    outcomes = []
    for e, h1_bars_for_event, h4_m15, h4_seq in zip(
        events, h1_bars, h4_m15_bars, h4_sequential_bars
    ):
        h1_outcome = evaluate(e, h1_bars_for_event, h1_policy)
        outcomes.append(h1_outcome)
        outcomes.append(evaluate(e, h4_m15, h4_policy))
        outcomes.append(evaluate(e, h4_seq, h4_seq_policy, h1_outcome))

    report = build_h1_h4_comparison(
        events, outcomes,
        h1_policy=h1_policy,
        h4_policy=h4_policy,
        h4_sequential_policy=h4_seq_policy,
        minimum_sample=2,
    )
    assert report["h1_all_matured"]["target_first_success_rate_pct"] == 50.0
    assert report["h1_all_matured"]["horizon_directional_success_rate_pct"] == 100.0
    assert report["h4_m15_baseline"]["target_first_success_rate_pct"] == 33.33
    assert report["h4_after_any_mature_h1"]["target_first_success_rate_pct"] == 66.67
    assert report["h4_after_h1_target_first"]["target_first_success_rate_pct"] == 100.0
    assert report["h4_after_h1_horizon_positive"]["target_first_success_rate_pct"] == 100.0
    assert report["h4_after_h1_stop_first"]["target_first_success_rate_pct"] == 0.0
    assert report["h4_target_first_delta_vs_sequential_baseline_pp"] == 33.33
    assert report["h4_target_first_delta_vs_m15_baseline_pp"] == 66.67
    assert report["h4_after_h1_target_first"]["target_stop_statistically_informative"] is False


def test_outcomes_append_to_scanner_ledger_and_report_reads_verified_history(tmp_path):
    e = event("persisted")
    e["scanner_id"] = "CANDLE"
    append_events(tmp_path, "CANDLE", [e])
    h1 = MultiTimeframePolicy("1h", 1, 1, 1)
    h4 = MultiTimeframePolicy("4h", 1, 2, 2)
    h4_seq = MultiTimeframePolicy(
        "4h", 1, 2, 2, 0.0, "PRIOR_TIMEFRAME_CLOSE", "ANY_MATURED"
    )
    h1_result = evaluate_and_record_timeframe_outcome(
        e, [bar(high=102, low=99.5, close=101.5)], root=tmp_path,
        scanner_id="CANDLE", policy=h1, evaluated_at="2026-12-02T00:00:00Z",
        source=SOURCE, source_manifest_sha256=MANIFEST,
    )
    evaluate_and_record_timeframe_outcome(
        e, [bar("4h", closed="2026-12-01T14:15:00Z", high=103, low=99, close=102.5)],
        root=tmp_path, scanner_id="CANDLE", policy=h4,
        evaluated_at="2026-12-02T00:00:00Z", source=SOURCE,
        source_manifest_sha256=MANIFEST,
    )
    evaluate_and_record_timeframe_outcome(
        e, [bar("4h", opened="2026-12-01T11:15:00Z", closed="2026-12-01T15:15:00Z",
                high=104, low=100, close=103.8)],
        root=tmp_path, scanner_id="CANDLE", policy=h4_seq,
        evaluated_at="2026-12-02T00:00:00Z", source=SOURCE,
        source_manifest_sha256=MANIFEST, conditioning_outcome=h1_result,
    )
    report = build_scanner_h1_h4_report(
        tmp_path, "CANDLE", h1_policy=h1, h4_policy=h4,
        h4_sequential_policy=h4_seq, minimum_sample=1,
    )
    assert report["h1_matured_events"] == 1
    assert report["h4_m15_matured_events"] == 1
    assert report["h4_after_h1_matured_events"] == 1
    assert report["h4_after_h1_target_first"]["target_first_success_rate_pct"] == 100.0


def test_policy_rejects_non_numeric_thresholds():
    with pytest.raises(MultiTimeframeError, match="invalid_policy_threshold"):
        policy_cohort_id(MultiTimeframePolicy("1h", 2, None, 1))


def test_conditional_h4_rejects_mismatched_h1_direction():
    h1_policy = MultiTimeframePolicy("1h", 1, 1, 1)
    h4_seq_policy = MultiTimeframePolicy(
        "4h", 1, 1, 1, 0.0, "PRIOR_TIMEFRAME_CLOSE", "ANY_MATURED"
    )
    e = event("direction-check", "LONG")
    h1 = evaluate(e, [bar()], h1_policy)
    wrong_prior = dict(h1, direction="SHORT")
    with pytest.raises(MultiTimeframeError, match="conditioning_direction_mismatch"):
        evaluate(
            e,
            [bar("4h", opened="2026-12-01T11:15:00Z",
                 closed="2026-12-01T15:15:00Z")],
            h4_seq_policy,
            conditioning_outcome=wrong_prior,
        )


def test_statistics_support_h1_h4_daily_and_weekly_without_policy_mixing():
    policies = {
        "1h": MultiTimeframePolicy("1h", 1, 1, 1),
        "4h": MultiTimeframePolicy("4h", 1, 1, 1),
        "1d": MultiTimeframePolicy("1d", 1, 1, 1),
        "1w": MultiTimeframePolicy("1w", 1, 1, 1),
    }
    e = event("all-timeframes")
    outcomes = [
        evaluate(e, [bar("1h")], policies["1h"]),
        evaluate(e, [bar("4h", closed="2026-12-01T14:15:00Z")], policies["4h"]),
        evaluate(e, [bar("1d", closed="2026-12-02T10:15:00Z")], policies["1d"]),
        evaluate(e, [bar("1w", closed="2026-12-08T10:15:00Z")], policies["1w"]),
    ]
    report = build_timeframe_statistics([e], outcomes, policies=policies, minimum_sample=1)
    assert set(report["timeframes"]) == {"1h", "4h", "1d", "1w"}
    assert all(row["target_first_success_rate_pct"] == 100.0 for row in report["timeframes"].values())
    assert all(row["target_stop_statistically_informative"] for row in report["timeframes"].values())


def test_missing_future_bars_are_unavailable_not_pending():
    result = evaluate(event(), [], MultiTimeframePolicy("1h", 2, 1, 1))
    assert result["status"] == "UNAVAILABLE"
    assert result["outcome_class"] == "UNAVAILABLE"


def test_missing_reference_price_is_not_evaluable():
    e = event("missing-price")
    e["reference_close"] = None
    result = evaluate(e, [bar()], MultiTimeframePolicy("1h", 1, 1, 1))
    assert result["status"] == "NOT_EVALUABLE"
    assert result["reason"] == "missing_event_reference_close"


def test_horizon_directional_results_are_not_mixed_with_target_first_success():
    policy = MultiTimeframePolicy("1h", 1, 1, 1)
    events = [event("horizon-up"), event("horizon-down")]
    outcomes = [
        evaluate(events[0], [bar(high=100.5, low=99.5, close=100.5)], policy),
        evaluate(events[1], [bar(high=100.5, low=99.5, close=99.5)], policy),
    ]
    report = build_timeframe_statistics(
        events, outcomes, policies={"1h": policy}, minimum_sample=1,
    )["timeframes"]["1h"]
    assert report["target_first_success_rate_pct"] is None
    assert report["target_stop_denominator"] == 0
    assert report["horizon_directional_success_rate_pct"] == 50.0
    assert report["horizon_directional_denominator"] == 2


def test_sequential_h4_rejects_bars_opened_before_h1_close():
    h1_policy = MultiTimeframePolicy("1h", 1, 1, 1)
    h4_seq_policy = MultiTimeframePolicy(
        "4h", 1, 1, 1, 0.0, "PRIOR_TIMEFRAME_CLOSE", "ANY_MATURED"
    )
    e = event("no-overlap")
    h1 = evaluate(e, [bar()], h1_policy)
    overlapping = bar("4h", opened="2026-12-01T10:15:00Z",
                      closed="2026-12-01T14:15:00Z")
    with pytest.raises(MultiTimeframeError, match="overlaps_anchor"):
        evaluate(e, [overlapping], h4_seq_policy, conditioning_outcome=h1)


def test_sequential_h4_requires_a_mature_h1_outcome():
    h4_seq_policy = MultiTimeframePolicy(
        "4h", 1, 1, 1, 0.0, "PRIOR_TIMEFRAME_CLOSE", "ANY_MATURED"
    )
    with pytest.raises(MultiTimeframeError, match="conditioning_outcome_required"):
        evaluate(event("missing-h1"), [], h4_seq_policy)
