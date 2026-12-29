import csv
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MASTER = ROOT / "data/equity_master.csv"
YEAR_ZERO = ROOT / "data/equity_year_zero.json"
HISTORY = ROOT / "data/equity_price_history.jsonl"

EXPECTED_EXTRA = {
    "ADS.DE", "AIR.PA", "ALV.DE", "ASML.AS", "BABA", "BAYN.DE",
    "BNP.PA", "CBK.DE", "EL.PA", "ENR.DE", "IFX.DE", "IVG.MI",
    "MC.PA", "OR.PA", "RHM.DE", "RWE.DE", "SAP.DE", "VOW3.DE",
    "ASPI", "LAES", "QCLS", "QTEX", "COCOA", "WHEAT",
}


def read_master():
    with MASTER.open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream))


def read_jsonl(path):
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def test_year_zero_is_143_reference_cohort_and_master_keeps_24_extras():
    master = read_master()
    year_zero = json.loads(YEAR_ZERO.read_text(encoding="utf-8"))
    baseline = year_zero["observations"]
    master_tickers = {row["ticker"] for row in master}
    baseline_tickers = {row["ticker"] for row in baseline}

    assert len(master) == 167
    assert len(baseline) == 143
    assert len(baseline_tickers) == 143
    assert baseline_tickers <= master_tickers
    assert master_tickers - baseline_tickers == EXPECTED_EXTRA
    assert year_zero["quotes_ok"] == 143
    assert year_zero["quotes_pending"] == 0


def test_supplemental_instruments_are_not_removed_from_master():
    rows = {row["ticker"]: row for row in read_master()}
    assert len(EXPECTED_EXTRA) == 24
    assert all(ticker in rows for ticker in EXPECTED_EXTRA)
    assert sum(rows[t]["universe"] == "PREMIUM" for t in EXPECTED_EXTRA) == 17
    assert rows["BABA"]["universe"] == "USA"


def test_append_only_price_history_retains_every_year_zero_identity():
    baseline = json.loads(YEAR_ZERO.read_text(encoding="utf-8"))["observations"]
    history = read_jsonl(HISTORY)
    historical_tickers = {row.get("ticker") for row in history}
    assert len(history) >= len(baseline)
    assert {row["ticker"] for row in baseline} <= historical_tickers
    # History may grow; this test deliberately does not freeze its record count.
    assert all(row.get("ticker") and row.get("price") is not None for row in history)
