from io import BytesIO
from openpyxl import load_workbook
import pytest

from crypto_shadow.discovery import (YahooDiscovery, classify_quote, workbook_bytes, _query_intent, _annotate_semantic_match, normalize_candidate)
from crypto_shadow.monitor import run_scan


class FakeSearch:
    def __init__(self, query, **kwargs):
        self.kwargs = kwargs
        self.quotes = [
            {"symbol":"STLA.MI","shortname":"STELLANTIS NV","longname":"Stellantis N.V.",
             "quoteType":"EQUITY","exchange":"MIL","exchDisp":"Milan","currency":"EUR",
             "country":"Italy","score":90},
            {"symbol":"STLA","shortname":"Stellantis N.V. ADR","longname":"Stellantis N.V. American Depositary Shares",
             "quoteType":"EQUITY","exchange":"NYQ","exchDisp":"NYSE","currency":"USD",
             "country":"United States","typeDisp":"American Depositary Receipt","score":95},
            {"symbol":"STLAF","shortname":"Stellantis N.V.","quoteType":"EQUITY",
             "exchange":"PNK","exchDisp":"OTC Markets","currency":"USD","typeDisp":"ADR","score":60},
            {"symbol":"STLA.MI","shortname":"duplicate provider result","quoteType":"EQUITY",
             "exchange":"MIL","exchDisp":"Milan","currency":"EUR"},
        ]


def test_search_returns_all_unique_provider_quotes_and_never_downloads_m5():
    calls = []
    def factory(query, **kwargs):
        calls.append((query, kwargs))
        return FakeSearch(query, **kwargs)
    result = YahooDiscovery(factory).search("Stellantis")
    assert result["result_count"] == 3
    assert result["selection_required"] is True
    assert result["m5_downloaded"] is False
    assert result["m5_checked"] is False
    assert result["telegram_sent"] is False
    assert {x["symbol"] for x in result["results"]} == {"STLA.MI", "STLA", "STLAF"}
    assert calls[0][1]["max_results"] == 100
    assert calls[0][1]["news_count"] == 0
    assert calls[0][1]["lists_count"] == 0


def test_classification_separates_adr_otc_and_equity():
    assert classify_quote({"symbol":"X","quoteType":"EQUITY","typeDisp":"American Depositary Receipt"})[0] == "ADR_GDR"
    assert classify_quote({"symbol":"X","quoteType":"EQUITY","exchange":"PNK"})[0] == "OTC"
    assert classify_quote({"symbol":"X","quoteType":"EQUITY","exchange":"MIL"})[0] == "EQUITY"
    assert classify_quote({"symbol":"X","quoteType":"ETF"})[0] == "ETF_ETC_FUND"
    assert classify_quote({"symbol":"GC=F","quoteType":"FUTURE"})[0] == "FUTURE"


def test_candidate_identity_is_stable_and_raw_metadata_is_preserved():
    q = FakeSearch("x").quotes[0]
    a = YahooDiscovery(lambda *args, **kwargs: FakeSearch("x")).search("Stellantis")["results"][0]
    b = YahooDiscovery(lambda *args, **kwargs: FakeSearch("x")).search("Stellantis")["results"][0]
    assert a["instrument_id"] == b["instrument_id"]
    assert a["entity_id"]
    assert a["relationship_status"] == "NAME_GROUP_ONLY_NOT_ISSUER_VERIFIED"


def test_excel_export_routes_to_category_sheets_and_keeps_raw_metadata():
    result = YahooDiscovery(lambda *args, **kwargs: FakeSearch("x")).search("Stellantis")
    data = workbook_bytes(result)
    wb = load_workbook(data, read_only=True, data_only=True)
    assert {"MANIFEST","EQUITIES","ADR_GDR","OTC","ETF_ETC_FUND","INDICES",
            "COMMODITIES","FUTURES","CURRENCIES","CRYPTO","OTHER",
            "ALIASES_RELATIONS","PROVIDER_AUDIT"}.issubset(set(wb.sheetnames))
    assert wb["EQUITIES"].max_row == 2
    assert wb["ADR_GDR"].max_row == 3
    assert wb["OTC"].max_row == 2
    raw_rows = [wb["ADR_GDR"].cell(row, 21).value for row in range(2, wb["ADR_GDR"].max_row + 1)]
    assert any('"typeDisp": "American Depositary Receipt"' in raw for raw in raw_rows)
    assert any('"typeDisp": "ADR"' in raw for raw in raw_rows)
    wb.close()


def test_empty_query_and_provider_failure_are_explicit():
    with pytest.raises(ValueError, match="query_required"):
        YahooDiscovery().search(" ")
    def broken(*args, **kwargs):
        raise RuntimeError("provider unavailable")
    result = YahooDiscovery(broken).search("gold")
    assert result["provider_error"].startswith("RuntimeError:")
    assert result["result_count"] == 0


def test_flask_discovery_routes_are_authenticated_and_cached(monkeypatch):
    from crypto_shadow import runner
    class FakeDiscovery:
        calls = 0
        def search(self, query):
            self.calls += 1
            return YahooDiscovery(lambda *args, **kwargs: FakeSearch(query)).search(query)
    fake = FakeDiscovery()
    monkeypatch.setattr(runner, "_discovery", fake)
    runner._search_cache.clear()
    monkeypatch.setenv("SCANNER_API_KEY", "test-key")
    client = runner.app.test_client()
    assert client.get("/api/search?q=Stellantis").status_code == 401
    headers = {"X-API-Key":"test-key"}
    response = client.get("/api/search?q=Stellantis", headers=headers)
    assert response.status_code == 200
    assert response.get_json()["result_count"] == 3
    cards = [item["presentation"] for item in response.get_json()["results"]]
    assert len(cards) == 3
    assert all(card["data_state"] == "DISCOVERY_ONLY" for card in cards)
    assert all(card["resource_policy"]["provider_calls"] == 0 for card in cards)
    assert client.get("/api/search?q=Stellantis", headers=headers).status_code == 200
    assert fake.calls == 1
    export = client.get("/api/search/export.xlsx?q=Stellantis", headers=headers)
    assert export.status_code == 200
    assert export.mimetype == "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    assert fake.calls == 1


def test_scan_rejects_missing_explicit_symbols(monkeypatch):
    from crypto_shadow.runner import app
    monkeypatch.setenv("SCANNER_API_KEY", "test-key")
    response = app.test_client().post("/api/scan", headers={"X-API-Key":"test-key"}, json={})
    assert response.status_code == 400
    assert response.get_json()["error"] == "explicit_symbols_required_no_default_universe"


def test_category_query_uses_lookup_only_when_asset_class_is_explicit():
    class FakeLookup:
        def get_etf(self, count):
            assert count == 100
            return [{"symbol":"WORLD.ETF","shortname":"World ETF","quoteType":"ETF",
                     "exchange":"PCX","exchDisp":"NYSE Arca","currency":"USD"}]
    result = YahooDiscovery(
        search_factory=lambda *args, **kwargs: FakeSearch("ETFs"),
        lookup_factory=lambda query: FakeLookup(),
    ).search("global ETFs")
    assert result["lookup_method"] == "get_etf"
    assert result["lookup_result_count"] == 1
    assert any(x["symbol"] == "WORLD.ETF" and x["discovery_source"] == "Yahoo Lookup get_etf"
               for x in result["results"])


def test_scan_engine_has_no_default_universe():
    with pytest.raises(ValueError, match="explicit_symbols_required_no_default_universe"):
        run_scan()


def test_typo_tolerant_discovery_suggests_provider_name_without_rewriting_symbol():
    phrase, categories = _query_intent("ADR Prismian")
    assert phrase == "prismian"
    assert categories == ["ADR"]
    quote = {
        "symbol": "PRYMY", "shortname": "Prysmian S.p.A. ADR",
        "longname": "Prysmian S.p.A. American Depositary Shares",
        "quoteType": "EQUITY", "typeDisp": "American Depositary Receipt",
        "exchange": "PNK", "exchDisp": "OTC Markets", "currency": "USD",
        "country": "United States",
    }
    candidate = normalize_candidate(phrase, quote, "2026-12-21T00:00:00+00:00")
    results = _annotate_semantic_match(phrase, [candidate], categories)
    assert results[0]["symbol"] == "PRYMY"
    assert results[0]["category"] == "OTC"
    assert results[0]["category_match"] is True
    assert results[0]["query_correction"]["original"] == "prismian"
    assert results[0]["query_correction"]["suggested"] == "Prysmian S.p.A. ADR"


def test_category_intent_is_separate_from_issuer_and_never_promotes_equity_to_etf():
    phrase, categories = _query_intent("ETF QTEX")
    assert phrase == "qtex"
    assert categories == ["ETF"]
    equity = normalize_candidate(phrase, {
        "symbol": "QTEX", "longname": "QTREX Quantum Ltd.",
        "quoteType": "EQUITY", "exchange": "NMS", "currency": "USD",
    }, "2026-12-21T00:00:00+00:00")
    result = _annotate_semantic_match(phrase, [equity], categories)[0]
    assert result["category"] == "EQUITY"
    assert result["category_match"] is False
    assert result["symbol"] == "QTEX"
