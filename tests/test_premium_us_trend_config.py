import yaml
from pathlib import Path


def test_premium_us_policy_is_trendline_first_and_fail_safe():
    policy = yaml.safe_load(Path("config/premium_us_trend.yaml").read_text(encoding="utf-8"))
    assert policy["mode"] == "USA_PREMIUM"
    assert policy["universe"]["source_file"] == "config.yaml"
    assert policy["universe"]["source_key"] == "watchlist_us"
    assert policy["timeframes"]["weekly"]["source"] == "Yahoo Finance via yfinance"
    assert policy["timeframes"]["weekly"]["minimum_complete_bars"] == 52
    assert policy["timeframes"]["weekly"]["fallback"].startswith("Stooq daily")
    assert policy["timeframes"]["5m"]["preferred_source"] == "data/equity_price_history_us_recent.jsonl"
    assert policy["timeframes"]["1m"]["required_for_confirmation"] is False
    assert policy["collector"]["append_only"] is True
    assert policy["collector"]["recent_cache_file"] == "data/equity_price_history_us_recent.jsonl"
    assert policy["collector"]["legacy_close_only_rows_usable_for_ohlc"] is False
    assert policy["ranking"]["score_is_probability"] is False
    phases = [item["name"] for item in policy["ranking"]["phases"]]
    assert phases[:3] == ["fresh_confirmed_break", "near_prebreak", "fresh_break_partial"]
    assert policy["safety"]["no_synthetic_ohlc"] is True
