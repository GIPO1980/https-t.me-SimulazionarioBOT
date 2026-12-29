import csv
import subprocess
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CATALOG = ROOT / "data/canonical_listing_universe_214.csv"
VALIDATOR = ROOT / "scripts/validate_canonical_listing_universe_214.py"

def read():
    with CATALOG.open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream))

def test_canonical_214_perimeter_and_unique_listing_ids():
    rows = read()
    assert len(rows) == 214
    assert len({row["listing_id"] for row in rows}) == 214
    assert Counter(row["perimeter_lot"] for row in rows) == {
        "BASE169": 169, "GEM42": 42, "ALIBABA_HK": 1, "INDEX2": 2
    }
    assert {row["perimeter_id"] for row in rows} == {"CANONICAL_214"}

def test_alibaba_hk_is_distinct_from_nyse_adr_and_sdk_smoke_is_recorded():
    rows = read()
    hk = [row for row in rows if row["perimeter_lot"] == "ALIBABA_HK"]
    adr = [row for row in rows if row["isin"] == "US01609W1027"]
    assert len(hk) == len(adr) == 1
    hk, adr = hk[0], adr[0]
    assert (hk["ticker"], hk["isin"], hk["mic"], hk["currency"]) == (
        "9988", "KYG017191142", "XHKG", "HKD"
    )
    assert hk["market"] == "Hong Kong Stock Exchange"
    assert hk["segment"] == "Main Board"
    assert hk["tradingview_symbol_candidate"] == hk["resolved_symbol"] == "HKEX:9988"
    assert hk["sdk_version"] == "0.5.0"
    assert hk["sdk_quote_status"] == hk["sdk_m15_status"] == "SUCCESS"
    assert hk["sdk_m15_test_bars"] == "50"
    assert hk["m15_smoke_status"] == "SUCCESS_50_BARS"
    assert hk["m15_status"] == "SMOKE_TEST_ONLY_NOT_FULL_HISTORY"
    assert hk["sdk_tested_at_utc"] == ""
    assert (adr["ticker"], adr["isin"], adr["currency"]) == (
        "BABA", "US01609W1027", "USD"
    )
    assert hk["listing_id"] != adr["listing_id"]
    assert hk["identity_key"] != adr["identity_key"]

def test_lottomatica_current_identity_and_historical_alias_are_explicit():
    rows = {row["isin"]: row for row in read()}
    row = rows["IT0005541336"]
    assert row["ticker"] == "LTMC.MI"
    assert row["tradingview_symbol_candidate"] == row["resolved_symbol"] == "MIL:LTMC"
    assert row["mic"] == "MTAA"
    assert row["ticker_aliases"] == "LTM.MI|MIL:LTM"
    assert row["sdk_version"] == "0.5.0"
    assert row["sdk_quote_status"] == row["sdk_m15_status"] == "SUCCESS"
    assert row["sdk_m15_test_bars"] == "50"

def test_a2a_sdk_smoke_does_not_claim_mic_verification():
    rows = {row["isin"]: row for row in read()}
    row = rows["IT0001233417"]
    assert row["ticker"] == "A2A.MI"
    assert row["resolved_symbol"] == "MIL:A2A"
    assert row["sdk_version"] == "0.5.0"
    assert row["sdk_quote_status"] == row["sdk_m15_status"] == "SUCCESS"
    assert row["sdk_m15_test_bars"] == "50"
    assert row["identity_status"] == "ISIN_SYMBOL_MATCH_MIC_PENDING"
    assert row["mic"] == ""

def test_all_italian_equity_symbol_pages_have_recorded_web_provenance():
    rows = [row for row in read()
            if row["perimeter_lot"] == "BASE169" and row["ticker"].endswith(".MI")]
    assert len(rows) == 101
    for row in rows:
        assert row["internet_symbol_status"] in {
            "TRADINGVIEW_SYMBOL_PAGE_CONFIRMED",
            "CONFIRMED_TRADINGVIEW_SYMBOL",
            "CONFIRMED_OFFICIAL_BORSA_ITALIANA",
        }
        assert row["internet_symbol_source_url"].startswith("https://")
        if row["ticker"] != "LTMC.MI":
            assert row["tradingview_symbol_candidate"].startswith("MIL:")
        if row["internet_symbol_status"] == "TRADINGVIEW_SYMBOL_PAGE_CONFIRMED":
            expected = row["tradingview_symbol_candidate"].replace(":", "-")
            assert f"/symbols/{expected}/" in row["internet_symbol_source_url"]

def test_two_added_indices_have_sdk_smoke_evidence():
    rows = {row["listing_id"]: row for row in read()}
    expected = {
        "IDX_ITLMS": ("FTSE:ITLMS", "2890"),
        "IDX_PX1": ("EURONEXT:PX1", "2890"),
    }
    for listing_id, (symbol, bars) in expected.items():
        row = rows[listing_id]
        assert row["tradingview_symbol_candidate"] == symbol
        assert row["internet_symbol_status"] == "CONFIRMED_TRADINGVIEW_SYMBOL"
        assert row["sdk_version"] == "0.5.0"
        assert row["sdk_quote_status"] == row["sdk_m15_status"] == "SUCCESS"
        assert row["sdk_m15_test_bars"] == bars
        assert row["m15_status"] == "SMOKE_TEST_ONLY_NOT_FULL_HISTORY"

def test_all_eleven_commodity_rows_are_continuous_future_smoke_tested():
    rows = {row["ticker"]: row for row in read()}
    expected = {
        "BRENT": "ICEEUR:BRN1!", "WTI": "NYMEX:CL1!",
        "GASOLINE": "NYMEX:RB1!", "NATGAS": "NYMEX:NG1!",
        "COPPER": "COMEX:HG1!", "GOLD": "COMEX:GC1!",
        "SILVER": "COMEX:SI1!", "PLATINUM": "NYMEX:PL1!",
        "PALLADIUM": "NYMEX:PA1!", "COCOA": "ICEUS:CC1!",
        "WHEAT": "CBOT:ZW1!",
    }
    for ticker, symbol in expected.items():
        row = rows[ticker]
        assert row["instrument_class"] == "COMMODITY"
        assert row["contract_type"] == "CONTINUOUS_FUTURE"
        assert row["tradingview_symbol_candidate"] == symbol
        assert row["internet_symbol_status"] == "CONFIRMED_TRADINGVIEW_SYMBOL"
        assert row["sdk_version"] == "0.5.0"
        assert row["sdk_quote_status"] == row["sdk_m15_status"] == "SUCCESS"
        assert row["sdk_m15_test_bars"] == "50"
        assert row["m15_smoke_status"] == "SUCCESS_50_BARS"
    assert rows["COCOA"]["validation_group"] == "SEPARATE_VALIDATION"
    assert rows["WHEAT"]["validation_group"] == "SEPARATE_VALIDATION"

def test_gettex_candidates_keep_internet_and_sdk_states_separate():
    rows = read()
    candidates = {
        "GETTEX:ADS": ("DE000A1EWWW0", "CONFIRMED"),
        "GETTEX:IFX": ("DE0006231004", "UNVERIFIED"),
        "GETTEX:RHM": ("DE0007030009", "CONFIRMED"),
        "GETTEX:RWE": ("DE0007037129", "UNVERIFIED"),
        "GETTEX:NVD": ("US67066G1040", "CONFIRMED"),
    }
    for symbol, (isin, internet) in candidates.items():
        matches = [row for row in rows if row["gettex_tv_symbol_candidate"] == symbol]
        assert matches and all(row["isin"] == isin for row in matches)
        assert all(row["gettex_internet_status"] == internet for row in matches)
        assert all(row["gettex_sdk_version"] == "0.5.0" for row in matches)
        assert all(row["gettex_sdk_quote_status"] == "SUCCESS" for row in matches)
        assert all(row["gettex_sdk_m15_status"] == "SUCCESS" for row in matches)
        assert all(row["gettex_sdk_m15_test_bars"] == "50" for row in matches)
    assert not any(row["perimeter_lot"] == "GETTEX" for row in rows)

def test_catalog_validator_passes_without_rebuilding_or_mutating_catalog():
    before = CATALOG.read_bytes()
    subprocess.run(
        [sys.executable, str(VALIDATOR), "--catalog", str(CATALOG)],
        cwd=ROOT, check=True, capture_output=True, text=True
    )
    assert CATALOG.read_bytes() == before
