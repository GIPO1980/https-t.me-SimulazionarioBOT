from datetime import datetime, timezone
import pytest
import m15_provider_contract as pc

def _listing(): return {"provider_symbol":"MIL:AAA"}
def _window():
    return datetime(2026,12,1,tzinfo=timezone.utc),datetime(2026,12,2,tzinfo=timezone.utc)
def _payload():
    return {"provider_id":pc.EXPECTED_PROVIDER_ID,"provider_symbol":"MIL:AAA","timeframe":"15m",
      "bars":[{"timestamp_utc":"2026-12-01T09:00:00Z","open":10,"high":12,"low":9,"close":11,"volume":100,"is_closed":True}]}

def test_payload_validates_closed_ordered_m15_bars():
    since,until=_window(); out=pc.validate_provider_payload(_payload(),listing=_listing(),since_utc=since,until_utc=until)
    assert out["bar_count"]==1 and out["all_bars_closed"]

def test_payload_rejects_forming_bar():
    since,until=_window(); p=_payload(); p["bars"][0]["is_closed"]=False
    with pytest.raises(pc.ProviderContractError,match="forming"):
        pc.validate_provider_payload(p,listing=_listing(),since_utc=since,until_utc=until)

def test_payload_rejects_symbol_mismatch():
    since,until=_window(); p=_payload(); p["provider_symbol"]="MIL:OTHER"
    with pytest.raises(pc.ProviderContractError,match="symbol_mismatch"):
        pc.validate_provider_payload(p,listing=_listing(),since_utc=since,until_utc=until)

def test_payload_rejects_duplicate_or_unordered_timestamps():
    since,until=_window(); p=_payload(); p["bars"]=p["bars"]*2
    with pytest.raises(pc.ProviderContractError,match="strictly_increasing"):
        pc.validate_provider_payload(p,listing=_listing(),since_utc=since,until_utc=until)

def test_payload_rejects_naive_timestamps():
    since,until=_window(); p=_payload(); p["bars"][0]["timestamp_utc"]="2026-12-01T09:00:00"
    with pytest.raises(pc.ProviderContractError,match="invalid_ohlcv"):
        pc.validate_provider_payload(p,listing=_listing(),since_utc=since,until_utc=until)
