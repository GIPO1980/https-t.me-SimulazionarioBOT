from bnp_market_data import BNP_PAGES, _number, parse_bnp_tables

URL = "https://example.test/bnp"

def table_html(rows):
    return """<table><thead><tr><th>Nome</th><th>Ultimo prezzo</th><th>Variazione +/-</th>
    <th>Variazione %</th><th>Chiusura precedente</th><th>Ultimo aggiornamento</th></tr></thead>
    <tbody>""" + "".join("<tr>" + "".join(f"<td>{c}</td>" for c in row) + "</tr>" for row in rows) + "</tbody></table>"

def test_parse_current_price_when_percent_blank():
    row = parse_bnp_tables(table_html([["FTSE MIB INDEX","48.123,45","+12,5","","48.111,00","27.11.2026 10:04:22"]]),"Indici",URL)[0]
    assert row["price_text"] == "48.123,45" and row["price_field"] == "last_price"
    assert row["change_pct"] is None and row["source_stamp"] == "27.11.2026 10:04:22"

def test_fallback_previous_close_is_explicitly_labelled():
    row = parse_bnp_tables(table_html([["NASDAQ 100","No data","—","—","26.046,90","26.11.2026 22:00:24"]]),"Indici",URL)[0]
    assert row["price_text"] == "26.046,90" and row["price_field"] == "previous_close"

def test_missing_current_and_close_are_not_fabricated():
    row = parse_bnp_tables(table_html([["NVIDIA","No data","—","—","No data",""]]),"NASDAQ",URL)[0]
    assert row["price_text"] is None and row["price_field"] == "unavailable"

def test_us_equity_last_price_and_percent():
    row = parse_bnp_tables(table_html([["NVIDIA","162,82","-2,1","-1,27 %","164,92","27.11.2026 21:59:00"]]),"NASDAQ 100 USA stocks",URL)[0]
    assert row["name"] == "NVIDIA" and row["price_field"] == "last_price"
    assert row["change_pct"] == -1.27

def test_commodity_values_parse():
    row = parse_bnp_tables(table_html([["ORO","2.745,50","+10,4","+0,38 %","2.735,10","27.11.2026 10:00:00"]]),"Materie prime",URL)[0]
    assert row["price_text"] == "2.745,50" and row["change_pct"] == 0.38

def test_localized_number_formats():
    assert _number("48.123,45") == 48123.45
    assert _number("1,234.56") == 1234.56
    assert _number("-0,85 %") == -0.85
    assert _number("No data") is None and _number("—") is None

def test_sources_cover_us_stocks_commodities_and_fx():
    urls = " ".join(BNP_PAGES.values()).lower()
    for path in ("nasdaq-100","dow-jones","s-p-500","commodities","currencies"):
        assert path in urls

def test_duplicate_rows_are_kept_as_raw_observations():
    rows = parse_bnp_tables(table_html([["NVIDIA","162,82","0","0,0 %","162,82","stamp"]]*2),"USA stocks",URL)
    assert len(rows) == 2 and all(x["raw_row"].startswith("NVIDIA") for x in rows)

def test_column_order_does_not_depend_on_daily_change_column():
    html = """<table><thead><tr><th>Nome</th><th>Chiusura precedente</th><th>Ultimo prezzo</th></tr></thead>
    <tbody><tr><td>Brent</td><td>75,10</td><td>75,25</td></tr></tbody></table>"""
    row = parse_bnp_tables(html,"Materie prime",URL)[0]
    assert row["price_text"] == "75,25" and row["price_field"] == "last_price"

def test_previous_close_never_claimed_as_live():
    row = parse_bnp_tables(table_html([["DAX","No data","—","—","24.702,13","date"]]),"Indici",URL)[0]
    assert row["price_field"] == "previous_close"


def test_bnp_live_page_indication_on_heading_is_recognized():
    html = """<table><thead><tr><th>Indication on</th><th>Last</th><th>+/-</th><th>%</th><th>Close</th></tr></thead>
    <tbody><tr><td>FTSE MIB INDEX</td><td>No data</td><td>—</td><td>—</td><td>48.056,90</td></tr>
    <tr><td>DAX®</td><td>No data</td><td>—</td><td>—</td><td>24.702,13</td></tr></tbody></table>"""
    rows = parse_bnp_tables(html, "Indici", URL)
    assert [row["name"] for row in rows] == ["FTSE MIB INDEX", "DAX®"]
    assert all(row["price_field"] == "previous_close" for row in rows)
