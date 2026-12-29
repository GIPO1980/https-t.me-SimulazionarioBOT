import pytest


@pytest.mark.parametrize("status,expected", [
    ("TARGET_FIRST", "CONFIRMATION"),
    ("HORIZON_POSITIVE", "CONFIRMATION"),
    ("STOP_FIRST", "CONTRADICTION"),
    ("HORIZON_NEGATIVE", "CONTRADICTION"),
    ("HORIZON_NEUTRAL", "NEUTRAL"),
    ("AMBIGUOUS_SAME_BAR", "AMBIGUOUS"),
    ("PENDING", "PENDING"),
    ("UNAVAILABLE", "UNAVAILABLE"),
    ("NOT_EVALUABLE", "NOT_EVALUABLE"),
    ("ERROR", "ERROR"),
])
def test_shared_outcome_classes(status, expected):
    assert classify_status(status) == expected
    assert normalize_outcome({"status": status})["outcome_class"] == expected


def test_false_breakout_is_an_explicit_diagnostic_not_a_synonym_for_all_failures():
    row = normalize_outcome({"status": "STOP_FIRST", "outcome_detail": "FALSE_BREAKOUT"})
    assert row["outcome_class"] == "CONTRADICTION"
    assert row["outcome_detail"] == "FALSE_BREAKOUT"


def test_rejects_classification_that_disagrees_with_raw_status():
    with pytest.raises(ValueError, match="outcome_class_status_mismatch"):
        normalize_outcome({"status": "STOP_FIRST", "outcome_class": "CONFIRMATION"})


def test_rejects_unknown_diagnostic_detail():
    with pytest.raises(ValueError, match="unknown_outcome_detail"):
        normalize_outcome({"status": "STOP_FIRST", "outcome_detail": "WIN"})
