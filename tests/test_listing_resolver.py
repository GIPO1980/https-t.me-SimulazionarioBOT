from types import SimpleNamespace

import pytest

from listing_resolver import (
    ListingRequest,
    resolve_catalog,
    resolve_listing,
    resolution_record,
    tradingview_search_adapter,
)


def test_sdk_model_object_is_normalized_and_exact_isin_market_segment_resolves():
    request = ListingRequest(
        listing_id="GEM-ADIDAS", name="adidas AG", ticker="1ADS",
        market="GEM", isin="DE000A1EWWW0", area="GEM42",
        accepted_exchanges=("MIL",), required_segment="GEM",
    )
    sdk_row = SimpleNamespace(
        symbol="1ADS", exchange="MIL", description="adidas AG",
        type="stock", currency="EUR", isin="DE000A1EWWW0",
        market_segment="GEM",
    )
    result = resolve_listing(request, lambda q: [sdk_row])
    assert result.status == "RESOLVED"
    assert result.selected.exchange == "MIL"
    assert result.selected.segment == "GEM"


@pytest.mark.parametrize("exchange", ["XETR", "GETTEX", "EUROTLX"])
def test_german_or_eurotlx_listing_is_never_resolved_as_gem(exchange):
    request = ListingRequest(
        listing_id="GEM-ADIDAS", name="adidas AG", ticker="1ADS",
        market="GEM", isin="DE000A1EWWW0", area="GEM42",
        accepted_exchanges=("MIL",), required_segment="GEM",
    )
    row = {
        "full_symbol": f"{exchange}:ADS", "description": "adidas AG",
        "exchange": exchange, "isin": "DE000A1EWWW0",
        "type": "stock", "currency": "EUR",
    }
    result = resolve_listing(request, lambda q: [row])
    assert result.status == "IDENTITY_UNVERIFIED"
    assert result.selected is None


def test_milan_exchange_without_verified_gem_segment_is_not_enough():
    request = ListingRequest(
        listing_id="GEM-ADIDAS", name="adidas AG", ticker="1ADS",
        market="GEM", isin="DE000A1EWWW0", area="GEM42",
        accepted_exchanges=("MIL",),
    )
    row = {
        "full_symbol": "MIL:ADS", "description": "adidas AG",
        "exchange": "MIL", "isin": "DE000A1EWWW0",
        "type": "stock", "currency": "EUR",
    }
    result = resolve_listing(request, lambda q: [row])
    assert result.status == "IDENTITY_UNVERIFIED"
    assert result.reason == "required_market_segment_not_proven"
    assert result.selected is None


def test_same_isin_does_not_merge_primary_and_gem_listings():
    request = ListingRequest(
        listing_id="GEM-ADIDAS", name="adidas AG", ticker="1ADS",
        market="GEM", isin="DE000A1EWWW0", area="GEM42",
        accepted_exchanges=("MIL",), required_segment="GEM",
    )
    rows = [
        {"full_symbol": "XETR:ADS", "description": "adidas AG",
         "exchange": "XETR", "isin": "DE000A1EWWW0", "type": "stock"},
        {"full_symbol": "MIL:ADS", "description": "adidas AG",
         "exchange": "MIL", "isin": "DE000A1EWWW0", "type": "stock",
         "market_segment": "GEM"},
    ]
    result = resolve_listing(request, lambda q: rows)
    assert result.status == "RESOLVED"
    assert result.selected.exchange == "MIL"
    assert result.selected.segment == "GEM"
    assert len(result.candidates) == 2


def test_tradingview_adapter_uses_global_search_and_preserves_sdk_objects():
    class FakeTradingView:
        def __init__(self):
            self.calls = []

        def search_symbols(self, text, *, search_type, country, lang):
            self.calls.append((text, search_type, country, lang))
            return [SimpleNamespace(
                symbol="ADS", exchange="XETR", description="adidas AG",
                type="stock", currency="EUR", isin="DE000A1EWWW0",
            )]

    tv = FakeTradingView()
    search = tradingview_search_adapter(tv)
    result = list(search("adidas AG"))
    assert tv.calls == [("adidas AG", "stocks", "", "en")]
    assert result[0].symbol == "ADS"


def test_current_isin_wins_and_old_isin_is_not_current_listing():
    request = ListingRequest(
        listing_id="FRGT", name="Freight Technologies Inc.",
        ticker="FRGT", market="NASDAQ",
        isin="VGG514131702", isin_aliases=("VGG514131629",),
    )
    results = [
        {"full_symbol": "NASDAQ:FRGT", "description": "Freight Technologies Inc.",
         "exchange": "NASDAQ", "isin": "VGG514131629", "type": "stock"},
        {"full_symbol": "NASDAQ:FRGT", "description": "Freight Technologies Inc.",
         "exchange": "NASDAQ", "isin": "VGG514131702", "type": "stock"},
    ]
    result = resolve_listing(request, lambda q: results)
    assert result.status == "RESOLVED"
    assert result.selected.isin == "VGG514131702"


def test_historical_isin_alone_is_not_accepted():
    request = ListingRequest(
        listing_id="FRGT", name="Freight Technologies Inc.",
        ticker="FRGT", market="NASDAQ",
        isin="VGG514131702", isin_aliases=("VGG514131629",),
    )
    old = {"full_symbol": "NASDAQ:FRGT", "description": "Freight Technologies Inc.",
           "exchange": "NASDAQ", "isin": "VGG514131629", "type": "stock"}
    result = resolve_listing(request, lambda q: [old])
    assert result.status == "HISTORICAL_ISIN_ONLY"
    assert result.selected is None


def test_ambiguous_matching_listings_are_not_first_result_wins():
    request = ListingRequest(
        listing_id="X", name="Example Corp", ticker="EXM",
        market="NASDAQ", isin="US0000000001",
    )
    rows = [
        {"full_symbol": "NASDAQ:EXM", "description": "Example Corp",
         "exchange": "NASDAQ", "isin": "US0000000001", "type": "stock"},
        {"full_symbol": "NASDAQ:EXM.A", "description": "Example Corp",
         "exchange": "NASDAQ", "isin": "US0000000001", "type": "stock"},
    ]
    result = resolve_listing(request, lambda q: rows)
    assert result.status == "AMBIGUOUS"
    assert result.selected is None
    assert resolution_record(result)["candidate_count"] == 2


def test_search_api_error_is_reported_without_fallback():
    request = ListingRequest(
        listing_id="X", name="Example Corp", ticker="EXM", market="NASDAQ",
        isin="US0000000001",
    )

    def fail(_):
        raise TimeoutError("provider timeout")

    result = resolve_listing(request, fail)
    assert result.status == "API_ERROR"
    assert "TimeoutError" in result.reason


def test_missing_gem_exchange_mapping_does_not_guess_venue():
    request = ListingRequest(
        listing_id="GEM-APPLE", name="Apple", ticker="1AAPL",
        market="GEM", isin="US0378331005", area="GEM42",
        required_segment="GEM",
    )
    row = {"full_symbol": "MIL:AAPL", "description": "Apple Inc.",
           "exchange": "GETTEX", "isin": "US0378331005", "type": "stock",
           "market_segment": "GEM"}
    result = resolve_listing(request, lambda q: [row])
    assert result.status == "IDENTITY_UNVERIFIED"
    assert result.selected is None


def test_batch_resolver_requires_exactly_211_unique_listing_ids():
    request = ListingRequest(
        listing_id="X", name="Example Corp", ticker="EXM",
        market="NASDAQ", isin="US0000000001",
    )
    with pytest.raises(ValueError, match="listing_count_mismatch"):
        resolve_catalog([request], lambda q: [], expected_count=211)

    duplicate = ListingRequest(
        listing_id="X", name="Example Corp", ticker="EXM",
        market="NASDAQ", isin="US0000000001",
    )
    with pytest.raises(ValueError, match="listing_ids_must_be_nonempty_and_unique"):
        resolve_catalog([request, duplicate], lambda q: [], expected_count=2)
