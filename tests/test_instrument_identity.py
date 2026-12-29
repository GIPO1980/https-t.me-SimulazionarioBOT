import pytest

from instrument_identity import canonical_series_id, instrument_record, normalize_listing_ticker, normalize_memberships


def test_exchange_qualified_tickers_resolve_to_distinct_listing_series():
    assert canonical_series_id("ENI.MI") == "XMIL:ENI.MI"
    assert canonical_series_id("ENI.L") == "XLON:ENI.L"


def test_same_ticker_on_distinct_venues_is_not_deduplicated():
    assert canonical_series_id("ABC", venue="XMIL") != canonical_series_id("ABC", venue="XNYS")


def test_listing_id_is_stable_and_issuer_identity_is_not_used():
    assert canonical_series_id("ABC", listing_id="ISINLISTING-IT-001") == "LISTING:ISINLISTING-IT-001"
    assert canonical_series_id("ABC", listing_id="ADR-US-001") != canonical_series_id("ABC", listing_id="ORD-IT-001")


def test_memberships_are_normalized_without_changing_series_identity():
    record = instrument_record("ENI.MI", memberships=["fineco_fixlev", "ftse_mib", "FTSE_MIB"])
    assert record["series_id"] == "XMIL:ENI.MI"
    assert record["memberships"] == ["FINECO_FIXLEV", "FTSE_MIB"]
    assert record["collection_status"] == "ACTIVE"


def test_collection_status_is_validated():
    with pytest.raises(ValueError, match="invalid_collection_status"):
        instrument_record("ENI.MI", collection_status="DELETE")


def test_paris_provider_suffix_is_removed_only_for_eur_quotes():
    assert normalize_listing_ticker("LAES.PA", "EUR") == "LAES"
    assert normalize_listing_ticker("LAES.PA", "€") == "LAES"
    assert normalize_listing_ticker("LAES.PA", "USD") == "LAES.PA"
    assert normalize_listing_ticker("LAES.PA", None) == "LAES.PA"
    assert normalize_listing_ticker("LAES", "EUR") == "LAES"


def test_normalized_paris_symbol_keeps_distinct_venue_series():
    paris_ticker = normalize_listing_ticker("LAES.PA", "EUR")
    assert canonical_series_id(paris_ticker, venue="XPAR") == "XPAR:LAES"
    assert canonical_series_id("LAES", venue="XNAS") == "XNAS:LAES"
    assert canonical_series_id(paris_ticker, venue="XPAR") != canonical_series_id("LAES", venue="XNAS")
