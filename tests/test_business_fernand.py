import pytest

from business_pose_scoring import (
    ALL_SIGNALS, CONTEXTUAL_SIGNALS, DIRECTIONAL_SIGNALS,
    score_pose, rank_poses, weight_for_distance, validate as validate_scoring,
)
from business_fernand_oroscopo import (
    CONFIGURATIONS, get_configuration, get_daily_sign, get_pose_number,
    build_fernand_payload, validate as validate_oroscopo,
)
from datetime import date


def test_catalogue_has_exactly_24_business_signals():
    assert len(ALL_SIGNALS) == 24
    assert len(DIRECTIONAL_SIGNALS) == 20
    assert len(CONTEXTUAL_SIGNALS) == 4
    assert validate_scoring()["ok"]


def test_temporal_decay_is_exact():
    assert weight_for_distance(0) == 1.0
    assert weight_for_distance(1) == pytest.approx(0.96)
    assert weight_for_distance(2) == pytest.approx(0.9216)
    assert weight_for_distance(5) == pytest.approx(0.96 ** 5)


def test_absent_evidence_is_not_a_bearish_vote():
    result = score_pose({"ema_3_7": None, "macd": {"status": "missing"}})
    assert result["signals_available"] == 0
    assert result["directional_score"] is None
    assert result["classification"] == "INSUFFICIENT_EVIDENCE"


def test_correlated_ema_signals_form_one_group():
    result = score_pose({
        "ema_3_7": {"score": 1.0, "age_bars": 0},
        "distanza_prezzo_ema": {"score": -1.0, "age_bars": 0},
        "pendenza_ema": {"score": 1.0, "age_bars": 0},
    })
    assert result["directional_groups_available"] == 1
    assert len(result["directional_groups"]) == 1
    assert result["directional_score"] == pytest.approx(1.0 / 3.0)


def test_contextual_score_is_separate_from_directional_score():
    result = score_pose({
        "ema_3_7": 1.0,
        "atr_volatilita": {"score": -1.0, "age_bars": 0},
    })
    assert result["directional_score"] == 1.0
    assert result["contextual_score"] == -1.0
    assert result["composite_score"] is None
    assert result["is_probability"] is False


def test_duplicate_evidence_id_is_not_counted_twice():
    result = score_pose({
        "ema_3_7": {"score": 1.0, "evidence_id": "same"},
        "macd": {"score": -1.0, "evidence_id": "same"},
    })
    assert result["signals_available"] == 1


def test_rank_poses_does_not_invent_composite_probability():
    ranked = rank_poses({
        "posa_A": {"ema_3_7": 1.0},
        "posa_B": {"ema_3_7": -1.0},
    })
    assert ranked[0]["pose"] == "posa_A"
    assert all(item["is_probability"] is False for item in ranked)


def test_twelve_configurations_and_inverse_pose_mapping():
    assert len(CONFIGURATIONS) == 12
    assert get_pose_number("ariete") == 12
    assert get_pose_number("pesci") == 1
    assert len({get_pose_number(sign) for sign in CONFIGURATIONS}) == 12
    assert validate_oroscopo()["ok"]


def test_daily_sign_does_not_select_technical_pose():
    assert get_daily_sign(date(2026, 12, 30)) == "Capricorno"
    payload = build_fernand_payload(None, scoring={"directional_score": 0.8})
    assert payload["status"] == "NOT_DETERMINABLE"
    assert payload["pose_number"] is None


def test_selected_configuration_requires_real_original_pose_asset_when_map_given():
    with pytest.raises(FileNotFoundError):
        build_fernand_payload("ariete", pose_assets={})
    payload = build_fernand_payload("ariete", pose_assets={12: "assets/fernand/pose_12.png"})
    assert payload["pose_number"] == 12
