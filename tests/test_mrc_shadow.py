import pytest
from mrc_shadow import (
    append_observations, append_outcomes, build_shadow_report,
    evaluate_mature_outcome, make_observation, training_eligible,
)


def obs(scanner="CANDLE", stamp="2026-12-01T10:00:00Z", **extra):
    row = {
        "scanner_id": scanner, "ticker": "AAA.MI", "listing_id": "AAA.MI|XMIL",
        "mic": "XMIL", "timeframe": "15m", "bar_timestamp": stamp,
        "pattern_id": "HAMMER", "direction": "LONG", "entry_reference": 100,
        "stop_reference": 98, "target_reference": 104, "horizon_bars": 2,
        "data_manifest_sha256": "a" * 64,
    }
    row.update(extra)
    return row


def test_first_observation_identity_includes_scanner_and_is_idempotent(tmp_path):
    path = tmp_path / "events.jsonl"
    candle = make_observation(obs("CANDLE"))
    long = make_observation(obs("LONG"))
    assert candle["event_id"] != long["event_id"]
    assert append_observations([obs("CANDLE")], path) == 1
    assert append_observations([obs("CANDLE")], path) == 0


def test_observation_rejects_missing_identity_and_m1_m5_signal():
    with pytest.raises(ValueError):
        make_observation({"scanner_id": "CANDLE", "ticker": "AAA", "timeframe": "15m"})
    with pytest.raises(ValueError):
        make_observation(obs(timeframe="5m", is_signal=True))


def test_target_first_and_maturity_require_certified_provenance():
    event = make_observation(obs())
    bars = [
        {"timestamp": "2026-12-01T10:15:00Z", "high": 102, "low": 99, "close": 101, "closed": True},
        {"timestamp": "2026-12-01T10:30:00Z", "high": 105, "low": 100, "close": 104, "closed": True},
    ]
    outcome = evaluate_mature_outcome(event, bars, evaluated_at="2026-12-01T10:30:01Z",
        horizon_end="2026-12-01T10:30:00Z", source="FRATTAB_CERTIFIED", source_manifest_sha256="b"*64)
    assert outcome["status"] == "TARGET_FIRST"
    assert training_eligible(event, outcome)
    with pytest.raises(ValueError):
        append_outcomes([{**outcome, "source": "Yahoo Finance"}], "/tmp/invalid-mrc-outcomes.jsonl")
    with pytest.raises(ValueError):
        evaluate_mature_outcome(event, bars, evaluated_at="2026-12-01T10:30:01Z", source="Yahoo Finance", source_manifest_sha256="")


def test_same_bar_target_stop_is_ambiguous_not_a_win_or_loss():
    event = make_observation(obs())
    outcome = evaluate_mature_outcome(event, [{"timestamp": "2026-12-01T10:15:00Z", "high": 105,
        "low": 97, "close": 101}], evaluated_at="2026-12-01T10:15:01Z",
        source="FRATTAB_CERTIFIED", source_manifest_sha256="b"*64)
    assert outcome["status"] == "AMBIGUOUS_SAME_BAR"
    assert not training_eligible(event, outcome)


def test_horizon_not_mature_remains_pending():
    event = make_observation(obs())
    bars = [{"timestamp": "2026-12-01T10:15:00Z", "high": 102, "low": 99, "close": 101}]
    outcome = evaluate_mature_outcome(event, bars, evaluated_at="2026-12-01T10:15:01Z",
        source="FRATTAB_CERTIFIED", source_manifest_sha256="b"*64)
    assert outcome["status"] == "PENDING"


def test_report_prioritizes_candle_but_keeps_failure_rates_for_every_scanner():
    observations = [make_observation(obs("CANDLE")), make_observation(obs("LONG")),
                    make_observation(obs("GAP_FAKE"))]
    outcomes = []
    for event, status, idx in [(observations[0], "TARGET_FIRST", 0),
                               (observations[1], "STOP_FIRST", 1),
                               (observations[2], "STOP_FIRST", 2)]:
        outcomes.append({"event_id": event["event_id"], "status": status,
                         "outcome_id": str(idx), "source_manifest_sha256": "b"*64})
    report = build_shadow_report(observations, outcomes)
    assert report["mode"] == "SHADOW" and report["operational_effect"] is False
    assert report["by_scanner"]["CANDLE"]["success_rate_pct"] == 100
    assert report["by_scanner"]["LONG"]["failure_rate_pct"] == 100
    assert report["by_scanner"]["GAP_FAKE"]["failure_rate_pct"] == 100
    assert report["by_scanner"]["CANDLE"]["priority_rank"] < report["by_scanner"]["LONG"]["priority_rank"]


def test_command_failure_rates_are_reported_separately():
    candle = make_observation(obs("CANDLE", command_id="/canDELE"))
    outcomes = [
        {"event_id": candle["event_id"], "status": "STOP_FIRST", "outcome_id": "c1"},
        {"event_id": trend["event_id"], "status": "TARGET_FIRST", "outcome_id": "t1"},
    ]
    report = build_shadow_report([candle, trend], outcomes)
    assert report["by_command"]["/candele"]["failure_rate_pct"] == 100


def test_append_outcomes_is_append_only_and_deduplicated(tmp_path):
    path = tmp_path / "outcomes.jsonl"
    row = {"outcome_id": "one", "event_id": "event", "status": "PENDING"}
    assert append_outcomes([row], path) == 1
    assert append_outcomes([row], path) == 0
    assert len(path.read_text().splitlines()) == 1


def test_unapproved_source_and_early_evaluation_are_rejected():
    event = make_observation(obs())
    with pytest.raises(ValueError):
        evaluate_mature_outcome(event, [], evaluated_at="2026-12-01T10:00:00Z",
            horizon_end="2026-12-01T11:00:00Z", source="Yahoo Finance", source_manifest_sha256="b"*64)
    with pytest.raises(ValueError):
        evaluate_mature_outcome(event, [], evaluated_at="2026-12-01T10:00:00Z",
            horizon_end="2026-12-01T11:00:00Z", source="FRATTAB_CERTIFIED", source_manifest_sha256="b"*64)
