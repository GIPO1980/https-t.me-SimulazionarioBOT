from crypto_shadow.presentation import build_instrument_presentation


def test_etf_card_exposes_composition_without_extra_resource_use():
    card = build_instrument_presentation({
        "symbol": "VWCE.DE", "display_name": "Vanguard FTSE All-World",
        "category": "ETF_ETC_FUND", "subtype": "ETF", "exchange": "XETR",
        "currency": "EUR", "discovery_source": "Yahoo Search",
        "retrieved_at_utc": "2026-12-21T00:00:00+00:00", "metadata_status": "PARTIAL",
    })
    assert card["header"]["family"] == "ETF"
    assert card["data_state"] == "DISCOVERY_ONLY"
    composition = next(s for s in card["sections"] if s["key"] == "composition")
    assert {f["key"] for f in composition["fields"]} >= {"holdings", "weights", "top_10_weight"}
    assert composition["state"] == "NOT_REQUESTED"
    assert card["resource_policy"]["provider_calls"] == 0
    assert card["resource_policy"]["ohlcv_downloads"] == 0
    assert card["charts"] == []


def test_warrant_card_keeps_contract_terms_separate():
    card = build_instrument_presentation({
        "symbol": "QTEXW", "display_name": "QTREX Quantum Warrant",
        "category": "OTHER", "quote_type": "WARRANT",
    })
    assert card["header"]["family"] == "WARRANT"
    contract = next(s for s in card["sections"] if s["key"] == "contract")
    assert {f["key"] for f in contract["fields"]} >= {"strike", "expiry", "exercise_ratio"}
    assert all(f["value"] is None for s in card["sections"] for f in s["fields"])


def test_presentation_does_not_infer_warrant_from_ticker_suffix():
    card = build_instrument_presentation({
        "symbol": "QTEX", "display_name": "QTREX Quantum Ltd.",
        "category": "EQUITY", "quote_type": "EQUITY",
    })
    assert card["header"]["family"] == "EQUITY"
    assert "contract" not in {s["key"] for s in card["sections"]}



def test_source_links_never_invent_an_issuer_or_holdings_url():
    card = build_instrument_presentation({
        "symbol": "VWCE.DE", "display_name": "Vanguard FTSE All-World",
        "category": "ETF_ETC_FUND", "subtype": "ETF",
    })
    links = card["source_links"]
    assert any(link["status"] == "NOT_FOUND_NO_LINK_INVENTED" for link in links)
    assert not any(link["url"] for link in links)


def test_warrant_card_offers_sec_search_without_claiming_a_matched_filing():
    card = build_instrument_presentation({
        "symbol": "QTEXW", "display_name": "QTREX Quantum Warrant",
        "category": "OTHER", "quote_type": "WARRANT",
    })
    sec_links = [link for link in card["source_links"] if "sec.gov/edgar/search/" in link["url"]]
    assert len(sec_links) == 1
    assert sec_links[0]["status"] == "OFFICIAL_SEARCH_ROUTE_NOT_A_MATCHED_FILING"


def test_only_explicitly_verified_direct_source_urls_are_included():
    card = build_instrument_presentation({
        "symbol": "FUND.X", "category": "ETF_ETC_FUND", "subtype": "ETF",
        "official_holdings_url": "https://issuer.example/holdings.csv",
        "official_holdings_url_verified": True,
    })
    assert any(
        link["url"] == "https://issuer.example/holdings.csv"
        and link["status"] == "DIRECT_URL_VERIFIED"
        for link in card["source_links"]
    )
