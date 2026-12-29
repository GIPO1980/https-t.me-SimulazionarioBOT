import csv
import json

from openpyxl import load_workbook
from market_history_workbook import build_workbook


def _write_csv(path, headers, rows):
    with path.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=headers)
        writer.writeheader()
        writer.writerows(rows)


def test_workbook_has_daily_sheet_catalogue_and_yellow_premium(tmp_path):
    master = tmp_path / "master.csv"
    premium = tmp_path / "premium.csv"
    prices = tmp_path / "prices.jsonl"
    market = tmp_path / "market.jsonl"
    config = tmp_path / "commodities.yaml"
    audit = tmp_path / "kid_audit.jsonl"
    output = tmp_path / "workbook.xlsx"

    _write_csv(master, ["ticker", "company", "isin", "exchange", "universe", "currency"], [
        {"ticker": "AAA", "company": "Alpha", "isin": "US0000000001", "exchange": "NASDAQ", "universe": "USA", "currency": "USD"}
    ])
    _write_csv(premium, ["premium_name", "market", "master_ticker", "underlying_isin", "certificate_isin", "reconciliation_status", "isin_source", "isin_source_url"], [
        {"premium_name": "Alpha", "market": "USA", "master_ticker": "AAA", "underlying_isin": "", "certificate_isin": "", "reconciliation_status": "PENDING", "isin_source": "Vorvel product detail", "isin_source_url": "https://www.vorvel.eu/example"}
    ])
    price_rows = [
        {
            "ticker": "AAA", "isin": "US0000000001", "price": 12.5, "open": 12.0, "high": 13.0,
            "low": 11.9, "volume": 1000, "interval": "5m", "source": "test-feed",
            "quote_time": "2026-11-27T15:00:00+00:00", "captured_at": "2026-11-27T15:06:00+00:00",
            "currency": "USD"
        },
        {
            "ticker": "AAA", "isin": "US0000000001", "price": 13.5, "open": 12.5, "high": 13.7,
            "low": 12.4, "volume": 1200, "interval": "5m", "source": "test-feed",
            "quote_time": "2026-11-27T15:30:00+00:00", "captured_at": "2026-11-27T15:36:00+00:00",
            "currency": "USD"
        }
    ]
    prices.write_text("".join(json.dumps(row) + "\n" for row in price_rows), encoding="utf-8")
    market.write_text("", encoding="utf-8")
    audit.write_text("", encoding="utf-8")
    config.write_text(yaml_text := "collection_enabled: false\ninstruments: {}\n", encoding="utf-8")

    build_workbook(
        output_path=output,
        master_path=master,
        premium_path=premium,
        price_history_path=prices,
        market_history_path=market,
        kid_audit_path=audit,
        commodity_config_path=config,
    )

    workbook = load_workbook(output)
    assert {"Year_Zero", "Catalogo", "Premium", "Scadenze_KID", "Storico", "Copertura", "G_20261126", "G_20261127", "Indice_giorni"} <= set(workbook.sheetnames)
    assert workbook["Year_Zero"].max_row == 144
    premium_sheet = workbook["Premium"]
    assert premium_sheet["A2"].value == "Alpha"
    assert premium_sheet["D2"].value == "US0000000001"
    assert premium_sheet["A2"].fill.fgColor.rgb.endswith("FFF2CC")
    assert premium_sheet["H2"].hyperlink.target == "https://www.vorvel.eu/example"
    day_sheet = workbook["G_20261127"]
    assert day_sheet.max_row == 3
    assert day_sheet["J2"].value == 12.5
    assert day_sheet["J3"].value == 13.5
    coverage = workbook["Copertura"]
    aaa_coverage = next(row for row in coverage.iter_rows(min_row=2, values_only=True) if row[0] == "AAA")
    assert aaa_coverage[7] == 30
    assert aaa_coverage[9] == "GAP_5M_RILEVATO"


def test_agreed_premium_registry_contains_63_distinct_underlyings():
    from pathlib import Path
    import csv

    path = Path("data/premium_underlyings.csv")
    rows = list(csv.DictReader(path.open(encoding="utf-8-sig")))
    names = [row["premium_name"] for row in rows]
    assert len(names) == 63
    assert len(set(names)) == 63
    assert sum(bool(row.get("underlying_isin")) for row in rows) == 62
    assert sum(bool(row.get("master_ticker")) for row in rows) == 62
    unresolved = [row["premium_name"] for row in rows if not row.get("underlying_isin")]
    assert unresolved == ["SpaceX RG-A"]

    master_path = Path("data/equity_master.csv")
    master_rows = list(csv.DictReader(master_path.open(encoding="utf-8-sig")))
    master_tickers = {row["ticker"] for row in master_rows}
    assert all(row["master_ticker"] in master_tickers for row in rows if row.get("master_ticker"))
    assert {"RHM.DE", "BABA", "ASML.AS", "CBK.DE", "IFX.DE", "ALV.DE", "ENR.DE", "BAYN.DE", "ADS.DE", "SAP.DE", "VOW3.DE", "OR.PA", "IVG.MI", "MC.PA", "AIR.PA", "BNP.PA", "RWE.DE", "EL.PA"} <= master_tickers
