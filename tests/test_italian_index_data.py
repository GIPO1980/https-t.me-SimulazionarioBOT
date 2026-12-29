from italian_index_data import parse_itmc_page


def test_parse_official_itmc_quote():
    html = """<h1>FTSE Italia Mid Cap</h1>
    <div>FTSE Italia Mid Cap 61.152,26 +2,03%</div>
    <div>Data - Ora Ultimo Valore: 26/11/2026 - 17.40.00</div>"""
    quote = parse_itmc_page(html)
    assert quote["symbol"] == "ITMC"
    assert quote["price"] == 61152.26
    assert quote["change_pct"] == 2.03
    assert quote["source"] == "Borsa Italiana"


def test_missing_itmc_quote_is_none():
    assert parse_itmc_page("<h1>FTSE Italia Mid Cap</h1><p>No data</p>") is None
