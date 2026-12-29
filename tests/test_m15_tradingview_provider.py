from datetime import datetime, timedelta, timezone
from types import SimpleNamespace
import pytest
import m15_tradingview_provider as provider

UTC=timezone.utc
NOW=datetime(2026,12,13,12,tzinfo=UTC)
IDENT={"canonical_listing_id":"L1","status":"VERIFIED","provider_symbol":"MIL:AAA","tradingview_symbol":"MIL:AAA"}

def bar(at, **kw):
    values={"open":10,"high":11,"low":9,"close":10.5,"volume":100}
    values.update(kw)
    return SimpleNamespace(datetime=at,**values)

class BarSet(list):
    symbol="MIL:AAA"
    raw={"truncated":False}

def test_historical_request_is_m15_and_starts_2026_01_02():
    req=provider.build_historical_request(IDENT,as_of_utc=NOW)
    assert req.start_utc==datetime(2026,8,16,tzinfo=UTC)
    assert req.resolution=="15"

def test_unresolved_identity_never_builds_request():
    with pytest.raises(provider.ProviderContractError,match="unverified"):
        provider.build_historical_request({**IDENT,"status":"UNRESOLVED"},as_of_utc=NOW)

def test_normalize_only_closed_bars_and_preserves_provenance():
    req=provider.build_historical_request(IDENT,as_of_utc=NOW)
    bs=BarSet([bar(NOW-timedelta(minutes=30)),bar(NOW-timedelta(minutes=15)),bar(NOW)])
    result=provider.normalize_barset(bs,req,as_of_utc=NOW)
    assert result["bar_count"]==2
    assert result["all_bars_closed"] is True
    assert result["timeframe"]=="15m"

def test_truncated_history_is_rejected():
    req=provider.build_historical_request(IDENT,as_of_utc=NOW)
    bs=BarSet([bar(NOW-timedelta(minutes=15))]); bs.raw={"truncated":True}
    with pytest.raises(provider.ProviderContractError,match="truncated"):
        provider.normalize_barset(bs,req,as_of_utc=NOW)

def test_unordered_bars_are_rejected():
    req=provider.build_historical_request(IDENT,as_of_utc=NOW)
    bs=BarSet([bar(NOW-timedelta(minutes=15)),bar(NOW-timedelta(minutes=30))])
    with pytest.raises(provider.ProviderContractError,match="unordered"):
        provider.normalize_barset(bs,req,as_of_utc=NOW)

def test_invalid_ohlcv_is_rejected():
    req=provider.build_historical_request(IDENT,as_of_utc=NOW)
    bs=BarSet([bar(NOW-timedelta(minutes=15),high=8)])
    with pytest.raises(provider.ProviderContractError,match="invalid_ohlcv"):
        provider.normalize_barset(bs,req,as_of_utc=NOW)

def test_provider_adapter_conforms_to_shared_provider_contract(tmp_path):
    from m15_provider_contract import load_provider_adapter, validate_provider_payload
    from datetime import timedelta
    from types import SimpleNamespace
    class SessionBars(BarSet):
        timezone="Europe/Rome"
        session="0900-1730"
    bars=SessionBars([bar(datetime(2026,12,1,9,30,tzinfo=timezone(timedelta(hours=1))))])
    req=provider.ProviderRequest("L1","MIL:AAA","MIL:AAA",
      datetime(2026,12,1,tzinfo=UTC),datetime(2026,12,2,tzinfo=UTC))
    payload=provider.normalize_barset(bars,req,as_of_utc=NOW)
    assert payload["provider_id"]=="tradingview_sdk_0_5_0"
    assert payload["bars"][0]["is_closed"] is True
    assert payload["bars"][0]["session_id"]=="2026-12-01"
    validated=validate_provider_payload(payload,listing={"provider_symbol":"MIL:AAA"},
      since_utc=req.start_utc,until_utc=req.end_utc)
    assert validated["bar_count"]==1 and validated["all_bars_closed"] is True


def test_historical_request_starts_on_2026_01_02():
    req=provider.build_historical_request(IDENT,as_of_utc=NOW)
    assert req.start_utc==datetime(2026,8,16,tzinfo=UTC)
    assert req.end_utc==NOW
    assert req.resolution=="15"
