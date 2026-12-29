import top_registry


def test_record_top_cycle_keeps_included_and_excluded(monkeypatch):
    saved = {}
    monkeypatch.setattr(top_registry, "_create_json",
                        lambda path, payload, message: saved.update(path=path, payload=payload))
    records = [
        ("direction", {"symbol": "AAA", "side": "LONG", "price": 10, "score": 70}),
        ("trend", {"symbol": "AAA", "side": "LONG", "price": 10, "score": 75}),
        ("candle", {"symbol": "BBB", "side": "SHORT", "price": 20, "score": 60}),
    ]
    merged = [{
        "symbol": "AAA", "side": "LONG", "score": 74, "families": {"direction", "trend"},
        "independent_confirmations": 2, "score_details": {"direction": 70, "trend": 75},
        "price": 10,
    }]
    levels = {"price": 10, "target": 12, "stop": 9, "rr": 2, "eta": 4, "kind": "test"}
    top_registry.record_top_cycle(records, merged, [(merged[0], levels)], [(merged[0], levels)])
    rows = saved["payload"]["candidates"]
    aaa = next(x for x in rows if x["symbol"] == "AAA")
    bbb = next(x for x in rows if x["symbol"] == "BBB")
    assert aaa["status"] == "included"
    assert aaa["target"] == 12
    assert bbb["status"] == "excluded"
    assert "consenso insufficiente" in bbb["exclusion_reason"]
    assert saved["path"].startswith("data/top_registry/decisions/")


def test_usage_report_never_needs_or_returns_user_identifiers():
    report = {
        "days": 30, "queries": 8, "minimum_count": 5,
        "tickers": [("NVDA", 8)], "commands": [("analisi", 8)],
    }
    text = top_registry.format_usage_report(report)
    assert "NVDA" in text
    assert "ID Telegram" in text
    assert "username" in text


def test_top_performance_report_formats_included_excluded_and_scanner_sample_sizes():
    report = {
        "days": 90,
        "rows": 24,
        "groups": {
            "included:5d": {
                "n": 12, "wins": 8, "win_rate_pct": 66.7, "avg_return_pct": 1.25,
                "avg_mfe_pct": 2.1, "avg_mae_pct": -0.8,
                "target_first": 5, "stop_first": 2, "ambiguous": 1,
            },
            "excluded:5d": {
                "n": 12, "wins": 4, "win_rate_pct": 33.3, "avg_return_pct": -0.4,
                "avg_mfe_pct": 1.1, "avg_mae_pct": -1.4,
                "target_first": 2, "stop_first": 5, "ambiguous": 0,
            },
        },
        "scanners": {
            "fractal": {
                "n": 7, "wins": 5, "win_rate_pct": 71.4, "avg_return_pct": 1.8,
                "avg_mfe_pct": 2.4, "avg_mae_pct": -0.7,
                "target_first": 3, "stop_first": 1, "ambiguous": 0,
            }
        },
    }
    text = top_registry.format_top_performance_report(report)
    assert "INCLUSI contro ESCLUSI" in text
    assert "Inclusi: n=12" in text
    assert "Esclusi: n=12" in text
    assert "fractal: n=7" in text
    assert "non sono probabilità di successo" in text


def test_repo_config_accepts_existing_free_token(monkeypatch):
    monkeypatch.delenv("TOP_REGISTRY_TOKEN", raising=False)
    monkeypatch.setenv("Free_TOKEN", "test-token")
    monkeypatch.delenv("FREE_TOKEN", raising=False)
    token, repo, branch = top_registry._repo_config()
    assert token == "test-token"
    assert repo == "GIPO1980/simulazionario-bot"
    assert branch == "main"


def test_repo_config_prefers_canonical_token_over_free_token(monkeypatch):
    monkeypatch.setenv("TOP_REGISTRY_TOKEN", "canonical-token")
    monkeypatch.setenv("Free_TOKEN", "fallback-token")
    token, _, _ = top_registry._repo_config()
    assert token == "canonical-token"
