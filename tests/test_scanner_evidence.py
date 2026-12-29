import pytest

from scanner_ledger import LedgerError, append_events, make_event
from scanner_evidence import (
    append_adjudications, append_context_snapshots, append_opportunities,
    build_detector_statistics, make_context_snapshot, make_opportunity,
    read_scanner_evidence,
)

MANIFEST = "a" * 64
REFERENCE_MANIFEST = "b" * 64


def event():
    return make_event(
        "CANDLE",
        listing={"listing_id": "STLAM|XMIL", "ticker": "STLAM", "mic": "XMIL",
                 "currency": "EUR", "isin": "NL00150001Q9"},
        timeframe="15m", bar_close_time="2026-12-01T10:15:00Z",
        event_code="HAMMER", direction="LONG", scanner_version="1.0.0",
        config={"x": 1}, details={}, data_manifest_sha256=MANIFEST,
        reference_close=10.0,
    )


def opportunity(decision, linked_event=None, minute="15", event_record=None):
    return make_opportunity(
        "CANDLE", listing_id="STLAM|XMIL", timeframe="15m",
        window_close_time=f"2026-12-01T10:{minute}:00Z",
        scanner_version="1.0.0", config_sha256=(event_record["config_sha256"] if event_record else "c" * 64),
        data_manifest_sha256=MANIFEST, detector_decision=decision,
        event_id=linked_event,
        eligibility_reason="insufficient_history" if decision == "INELIGIBLE" else None,
    )


def adjudication(oid, label, suffix, status="ADJUDICATED"):
    return {
        "opportunity_id": oid, "adjudication_status": status,
        "reference_label": label, "reference_protocol_id": "CANDLE-GEOMETRY",
        "reference_protocol_version": "1.0.0", "reference_evidence_id": "evidence-" + suffix,
        "reference_manifest_sha256": REFERENCE_MANIFEST,
        "adjudicated_at": "2026-12-02T10:00:00Z",
    }


def test_opportunity_registry_includes_explicit_non_detections_and_is_append_only(tmp_path):
    e = event()
    append_events(tmp_path, "CANDLE", [e])
    detected = opportunity("DETECTED", e["event_id"], event_record=e)
    missed = opportunity("NOT_DETECTED", minute="30")
    assert append_opportunities(tmp_path, "CANDLE", [detected, missed]) == 2
    assert append_opportunities(tmp_path, "CANDLE", [detected, missed]) == 0
    saved = read_scanner_evidence(tmp_path, "CANDLE")["opportunities"]
    assert {row["detector_decision"] for row in saved} == {"DETECTED", "NOT_DETECTED"}


def test_opportunity_requires_event_link_only_for_detected(tmp_path):
    with pytest.raises(LedgerError, match="detected_opportunity_requires_event_id"):
        opportunity("DETECTED")
    with pytest.raises(LedgerError, match="non_detection_cannot_link_event"):
        opportunity("NOT_DETECTED", "evt")


def test_confusion_matrix_uses_only_independent_adjudicated_cases(tmp_path):
    e = event()
    append_events(tmp_path, "CANDLE", [e])
    e2 = make_event(
        "CANDLE", listing={"listing_id": "STLAM|XMIL", "ticker": "STLAM", "mic": "XMIL",
        "currency": "EUR", "isin": "NL00150001Q9"}, timeframe="15m",
        bar_close_time="2026-12-01T10:20:00Z", event_code="DOJI", direction="NEUTRAL",
        scanner_version="1.0.0", config={"x": 1}, details={}, data_manifest_sha256=MANIFEST,
    )
    append_events(tmp_path, "CANDLE", [e2])
    rows = [
        opportunity("DETECTED", e["event_id"], "15", e),
        opportunity("DETECTED", e2["event_id"], "20", e2),
        opportunity("NOT_DETECTED", minute="25"),
        opportunity("NOT_DETECTED", minute="30"),
        opportunity("NOT_RUN", minute="35"),
    ]
    append_opportunities(tmp_path, "CANDLE", rows)
    decisions = [
        adjudication(rows[0]["opportunity_id"], "PRESENT", "tp"),
        adjudication(rows[1]["opportunity_id"], "ABSENT", "fp"),
        adjudication(rows[2]["opportunity_id"], "PRESENT", "fn"),
        adjudication(rows[3]["opportunity_id"], "ABSENT", "tn"),
        adjudication(rows[4]["opportunity_id"], "PRESENT", "skip"),
    ]
    append_adjudications(tmp_path, "CANDLE", decisions)
    evidence = read_scanner_evidence(tmp_path, "CANDLE")
    stats = build_detector_statistics(evidence["opportunities"], evidence["adjudications"])
    assert (stats["true_positive"], stats["false_positive"]) == (1, 1)
    assert (stats["false_negative"], stats["true_negative"]) == (1, 1)
    assert stats["precision_pct"] == 50.0
    assert stats["recall_pct"] == 50.0
    assert stats["specificity_pct"] == 50.0
    assert stats["f1_pct"] == 50.0
    assert stats["excluded"] == {"INELIGIBLE_OR_UNSCORABLE": 1}


def test_adjudication_requires_versioned_independent_evidence(tmp_path):
    e = event()
    append_events(tmp_path, "CANDLE", [e])
    row = opportunity("DETECTED", e["event_id"], event_record=e)
    append_opportunities(tmp_path, "CANDLE", [row])
    bad = adjudication(row["opportunity_id"], "PRESENT", "bad")
    bad["reference_manifest_sha256"] = ""
    with pytest.raises(LedgerError, match="adjudication_requires_reference_manifest"):
        append_adjudications(tmp_path, "CANDLE", [bad])


def test_context_snapshot_requires_point_in_time_feature_provenance(tmp_path):
    e = event()
    append_events(tmp_path, "CANDLE", [e])
    features = {
        "atr_pct": {"value": 1.2, "unit": "percent", "observed_at": "2026-12-01T10:15:00Z",
                    "timeframe": "15m", "calculation_version": "atr-1.0", "source": "OHLCV"},
        "market_regime": {"value": None, "unit": "category", "observed_at": "2026-12-01T10:15:00Z",
                          "timeframe": "1h", "calculation_version": "regime-1.0",
                          "source": "OHLCV", "missing_reason": "insufficient_history"},
    }
    snapshot = make_context_snapshot("CANDLE", event_id=e["event_id"],
        as_of="2026-12-01T10:15:00Z", features=features, context_version="1.0.0")
    assert append_context_snapshots(tmp_path, "CANDLE", [snapshot]) == 1
    assert append_context_snapshots(tmp_path, "CANDLE", [snapshot]) == 0
    with pytest.raises(LedgerError, match="context_lookahead"):
        make_context_snapshot("CANDLE", event_id=e["event_id"],
            as_of="2026-12-01T10:15:00Z",
            features={"future": {"value": 1, "unit": "x", "observed_at": "2026-12-01T10:16:00Z",
                "timeframe": "15m", "calculation_version": "1", "source": "OHLCV"}},
            context_version="1.0.0")


def test_null_context_feature_requires_reason_and_source(tmp_path):
    e = event()
    with pytest.raises(LedgerError, match="context_null_requires_reason"):
        make_context_snapshot("CANDLE", event_id=e["event_id"], as_of=e["observed_at"],
            features={"volume": {"value": None, "unit": "ratio", "observed_at": e["observed_at"],
                "timeframe": "15m", "calculation_version": "1", "source": "OHLCV"}},
            context_version="1.0.0")


def test_opportunity_identity_is_stable_and_decision_rewrite_is_rejected(tmp_path):
    e = event()
    append_events(tmp_path, "CANDLE", [e])
    original = opportunity("DETECTED", e["event_id"], event_record=e)
    append_opportunities(tmp_path, "CANDLE", [original])
    revised = dict(original, detector_decision="NOT_DETECTED", event_id=None)
    with pytest.raises(LedgerError, match="immutable_record_conflict"):
        append_opportunities(tmp_path, "CANDLE", [revised])
