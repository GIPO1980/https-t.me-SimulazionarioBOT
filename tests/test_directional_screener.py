from directional_screener import WEIGHTS, format_report


def test_score_weights_sum_to_100():
    assert sum(WEIGHTS.values()) == 100
    assert WEIGHTS == {
        "technical": 30,
        "momentum": 25,
        "volume": 15,
        "volatility": 10,
        "news": 15,
        "sentiment": 5,
    }


def test_empty_screen_does_not_force_candidates():
    text = format_report("LONG", [])
    assert "Nessun candidato con entry, stop e target verificabili" in text
    assert "probabilità statistica" not in text
    assert "Pesi:" not in text
