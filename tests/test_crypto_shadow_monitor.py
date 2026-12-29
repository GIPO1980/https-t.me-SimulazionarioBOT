from datetime import datetime, timedelta, timezone
import pandas as pd
import pytest
from crypto_shadow.monitor import (
    YahooFinanceClient, analyze, validate_frame, default_universe,
    StateStore, telegram_message, run_scan,
)

BASE=pd.Timestamp("2026-12-01 09:00",tz="Europe/Rome")
def frame(n=100):
    idx=pd.date_range(BASE,periods=n,freq="15min")
    close=[100+i*.12+(i%7)*.03 for i in range(n)]
    return pd.DataFrame({"Open":[x-.02 for x in close],"High":[x+.2 for x in close],
        "Low":[x-.2 for x in close],"Close":close,"Volume":[1000+i for i in range(n)]},index=idx)

class FakeTicker:
    def __init__(self,data): self.data=data; self.calls=[]
    def history(self,**kwargs): self.calls.append(kwargs); return self.data
class Factory:
    def __init__(self,data): self.data=data; self.instances=[]
    def __call__(self,symbol):
        x=FakeTicker(self.data); self.instances.append((symbol,x)); return x

def test_yahoo_client_uses_31d_15m_and_closed_bars():
    recent_frame=frame()
    last_closed_open=pd.Timestamp.now(tz="UTC").floor("15min")-pd.Timedelta(minutes=15)
    recent_frame.index=pd.date_range(end=last_closed_open,periods=len(recent_frame),freq="15min")
    factory=Factory(recent_frame)
    got=YahooFinanceClient(factory).fetch("ENI.MI")
    assert len(got)==100
    assert (factory.instances[0][1].calls[0]["end"]-factory.instances[0][1].calls[0]["start"]).days==31
    assert factory.instances[0][1].calls[0]["interval"]=="15m"
    assert factory.instances[0][1].calls[0]["auto_adjust"] is False
    assert str(got.index.tz)=="UTC"


def test_yahoo_client_falls_back_to_wider_period_and_trims_to_31_days():
    recent_frame=frame()
    last_closed_open=pd.Timestamp.now(tz="UTC").floor("15min")-pd.Timedelta(minutes=15)
    recent_frame.index=pd.date_range(end=last_closed_open,periods=len(recent_frame),freq="15min")

    class FallbackTicker:
        def __init__(self): self.calls=[]
        def history(self,**kwargs):
            self.calls.append(kwargs)
            if "start" in kwargs:
                raise RuntimeError("bounded request rejected")
            assert kwargs["period"]=="3mo"
            return recent_frame

    ticker=FallbackTicker()
    client=YahooFinanceClient(lambda symbol:ticker)
    got=client.fetch("ENI.MI")
    assert len(ticker.calls)==2
    assert ticker.calls[0]["interval"]=="15m"
    assert ticker.calls[1]["period"]=="3mo"
    assert ticker.calls[1]["interval"]=="15m"
    assert (pd.Timestamp.now(tz="UTC")-got.index[0]).days<=31


def test_quality_gate_rejects_empty_naive_duplicate_and_bad_ohlc():
    with pytest.raises(ValueError,match="yahoo_empty_response"):
        validate_frame(pd.DataFrame(),"ENI.MI")
    f=frame(); f.index=f.index.tz_localize(None)
    with pytest.raises(ValueError,match="yahoo_timestamp_timezone_missing"):
        validate_frame(f,"ENI.MI")
    f=frame(); f.index=list(f.index[:-1])+[f.index[-2]]
    with pytest.raises(ValueError,match="duplicate_timestamp"):
        validate_frame(f,"ENI.MI")
    f=frame(); f.iloc[-1,f.columns.get_loc("High")]=1
    with pytest.raises(ValueError,match="ohlc_inconsistent"):
        validate_frame(f,"ENI.MI")

def test_intraday_gap_is_non_blocking_for_all_symbols():
    f=frame()
    f=f.drop(f.index[20])
    for symbol in ("ENI.MI", "BTC-USD", "ETH-USD"):
        validated=validate_frame(f,symbol)
        assert len(validated)==len(f)

def test_three_ema_pairs_vote_and_context_are_returned():
    result=analyze("ENI.MI",frame())
    assert set(result["votes"]["pairs"])=={"2/4","3/6","4/8"}
    assert result["direction"] in {"LONG","SHORT","NEUTRAL"}
    assert result["votes"]["long"]+result["votes"]["short"]<=3
    assert "breakout" in result and "nearest_fvg" in result
    assert "session_gap" in result and "volume_ratio" in result

def test_default_universe_contains_italy_and_official_indices():
    symbols,labels=default_universe()
    italian=[s for s in symbols if s.endswith(".MI")]
    assert len(italian)==100
    assert "^GDAXI" in symbols and "^GSPC" in symbols and "^IXIC" in symbols
    assert len(set(symbols))==len(symbols)

def test_scan_continues_after_one_listing_failure():
    class Client:
        def fetch(self,symbol):
            if symbol=="BAD.MI": raise ValueError("unavailable")
            return frame()
    result=run_scan(["ENI.MI","BAD.MI"],client=Client())
    assert result["requested"]==2 and result["evaluated"]==1
    assert result["errors"][0]["symbol"]=="BAD.MI"


def test_scan_fetches_each_exact_symbol_only_once_per_request():
    class Client:
        def __init__(self): self.calls=[]
        def fetch(self,symbol):
            self.calls.append(symbol)
            return frame()
    client=Client()
    result=run_scan(["ENI.MI","ENI.MI"],client=client)
    assert client.calls==["ENI.MI"]
    assert result["requested"]==2 and result["evaluated"]==1


def test_sqlite_scan_dedup_is_per_symbol_and_candle(tmp_path):
    result=analyze("ENI.MI",frame())
    store=StateStore(str(tmp_path/"state.sqlite"))
    assert store.record(result) is True
    assert store.record(result) is False

def test_telegram_message_contains_analysis_beyond_ema():
    result=analyze("ENI.MI",frame())
    message=telegram_message([result],"2026-12-21T12:00:00+00:00")
    assert "EMA 2/4, 3/6, 4/8" in message
    assert "Breakout" in message or "MARKET SCANNER" in message
    assert "RSI" in message and "volume" in message

def test_telegram_outbox_deduplicates(tmp_path):
    result=analyze("ENI.MI",frame())
    store=StateStore(str(tmp_path/"state.sqlite"))
    store.queue(result); store.queue(result)
    assert len(store.pending())==1

def test_telegram_can_be_enabled_after_first_non_telegram_scan(tmp_path):
    class Client:
        def fetch(self,symbol): return frame()
    class Notifier:
        def __init__(self): self.messages=[]
        def send(self,message): self.messages.append(message)
    store=StateStore(str(tmp_path/"state.sqlite"))
    notifier=Notifier()
    run_scan(["ENI.MI"],client=Client(),store=store,send_telegram=False)
    run_scan(["ENI.MI"],client=Client(),store=store,notifier=notifier,send_telegram=True)
    assert len(notifier.messages)==1
    run_scan(["ENI.MI"],client=Client(),store=store,notifier=notifier,send_telegram=True)
    assert len(notifier.messages)==1

def test_flask_health_and_universe_endpoints():
    from crypto_shadow.runner import app
    client=app.test_client()
    health=client.get("/health")
    assert health.status_code==200
    assert health.get_json()["interval"]=="15m"
    assert health.get_json()["service"]=="market-scanner-m15"
    payload=client.get("/api/universe").get_json()
    assert payload["italy_count"]==100
    assert len(payload["indices"])==8

def test_flask_scan_requires_api_key(monkeypatch):
    from crypto_shadow.runner import app
    monkeypatch.delenv("SCANNER_API_KEY",raising=False)
    response=app.test_client().post("/api/scan",json={"symbols":["ENI.MI"]})
    assert response.status_code==401
