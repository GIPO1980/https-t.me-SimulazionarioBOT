from datetime import datetime, timezone
import csv

from bnp_gap_quotes import collect_fresh_quotes, apply_quotes


def _master(path):
    rows = [{
        "ticker": "ENI.MI", "company": "Eni", "bnp_label": "",
        "exchange": "Borsa Italiana",
    }]
    with path.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)


def test_only_fresh_timestamped_bnp_last_price_is_used(tmp_path):
    master = tmp_path / "master.csv"
    _master(master)
    now = datetime(2026, 11, 27, 11, 10, tzinfo=timezone.utc)  # 12:10 Rome
    snapshot = {"raw_matches": [
        {"name": "ENI S.p.A.", "price_field": "last_price", "price_text": "24,500",
         "source_stamp": "27/11/2026 12:05"},
        {"name": "ENI S.p.A.", "price_field": "previous_close", "price_text": "23,900",
         "source_stamp": "27/11/2026 12:09"},
        {"name": "ENI S.p.A.", "price_field": "last_price", "price_text": "24,600",
         "source_stamp": "timestamp non individuato"},
    ]}
    quotes = collect_fresh_quotes(master, now=now, snapshot=snapshot)
    assert quotes["ENI.MI"]["price"] == 24.5
    assert quotes["ENI.MI"]["source"] == "BNP Paribas"
    assert quotes["ENI.MI"]["age_minutes"] == 5


def test_stale_bnp_quote_is_rejected(tmp_path):
    master = tmp_path / "master.csv"
    _master(master)
    now = datetime(2026, 11, 27, 11, 10, tzinfo=timezone.utc)
    snapshot = {"raw_matches": [{
        "name": "Eni", "price_field": "last_price", "price_text": "24,500",
        "source_stamp": "27/11/2026 11:00",
    }]}
    assert collect_fresh_quotes(master, now=now, snapshot=snapshot) == {}


def test_bnp_overlay_updates_spot_and_gap_distance_without_changing_gap_levels():
    item = {
        "symbol": "ENI.MI", "gap_side": "UP", "fill_price": 24.0,
        "gap_open": 24.8, "price": 24.4, "distance_pct": 1.67,
        "timestamp": "2026-11-27T11:00:00+01:00",
    }
    quote = {
        "price": 24.6, "source": "BNP Paribas",
        "timestamp": "2026-11-27T11:05:00+01:00", "age_minutes": 5,
    }
    result = apply_quotes([item], {"ENI.MI": quote})[0]
    assert result["price"] == 24.6
    assert result["fill_price"] == 24.0
    assert result["gap_open"] == 24.8
    assert result["price_source"] == "BNP Paribas"
    assert round(result["distance_pct"], 2) == 2.5


def test_bnp_price_that_has_filled_gap_removes_candidate():
    item = {
        "symbol": "ENI.MI", "gap_side": "UP", "fill_price": 24.0,
        "gap_open": 24.8, "price": 24.4, "distance_pct": 1.67,
    }
    quote = {
        "price": 23.99, "source": "BNP Paribas",
        "timestamp": "2026-11-27T11:05:00+01:00", "age_minutes": 5,
    }
    assert apply_quotes([item], {"ENI.MI": quote}) == []



def test_dax_index_maps_from_bnp_by_catalog_symbol_without_isin(tmp_path):
    master = tmp_path / "master.csv"
    with master.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=[
            "ticker", "isin", "company", "exchange", "currency", "universe",
        ])
        writer.writeheader()
        writer.writerow({
            "ticker": "DAX", "isin": "", "company": "DAX 40",
            "exchange": "XETRA", "currency": "EUR", "universe": "INDEX",
        })
    now = datetime(2026, 11, 27, 11, 10, tzinfo=timezone.utc)
    snapshot = {"raw_matches": [{
        "name": "DAX", "price_field": "last_price", "price_text": "25.430,17",
        "source_stamp": "27/11/2026 12:05",
    }]}
    quotes = collect_fresh_quotes(master, now=now, snapshot=snapshot)
    assert quotes["DAX"]["price"] == 25430.17
    assert quotes["DAX"]["source"] == "BNP Paribas"
