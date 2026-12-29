import pandas as pd
from equity_price_collector import _data_symbol,_latest_bar,_market_tz,_stooq_daily_quote

def test_latest_bar_returns_latest_non_null_close_and_volume():
    frame=pd.DataFrame({"Close":[10.0,None,10.5],"Volume":[100,0,150]},index=pd.to_datetime(["2026-11-27T09:00:00Z","2026-11-27T09:05:00Z","2026-11-27T09:10:00Z"]))
    stamp,price,volume=_latest_bar(frame)
    assert price==10.5 and volume==150
    assert stamp.isoformat()=="2026-11-27T09:10:00+00:00"

def test_index_symbols_are_included_in_five_minute_collector():
    from equity_price_collector import INDEX_SYMBOLS
    assert len(INDEX_SYMBOLS)==7 and INDEX_SYMBOLS["DAX"]=="^GDAXI"

def test_us_indices_and_commodity_exchange_use_new_york_clock():
    assert _market_tz({"ticker":"DJI","exchange":"NYSE"}).key=="America/New_York"
    assert _market_tz({"ticker":"GOLD","exchange":"COMEX"}).key=="America/New_York"

def test_commodity_catalog_has_11_instruments_and_9_stooq_pairings():
    import csv
    from pathlib import Path
    rows=list(csv.DictReader(Path("data/equity_master.csv").open(encoding="utf-8-sig")))
    commodities=[r for r in rows if r["universe"]=="COMMODITY"]
    assert len(commodities)==11
    paired=[r for r in commodities if r["stooq_symbol"]]
    assert len(paired)==9
    assert all(r["yahoo_symbol"].endswith("=F") and r["stooq_symbol"].endswith(".f") for r in paired)
    assert {r["bnp_label"] for r in paired}=={"BRENT OIL","PETROLIO WTI","NATURAL GAS","ORO","ARGENTO","RAME","PLATINO","PALLADIO","BENZINA"}
    unpaired={r["ticker"] for r in commodities if not r["stooq_symbol"]}
    assert unpaired=={"COCOA","WHEAT"}

def test_stooq_daily_fallback_is_newer_than_master_session(monkeypatch):
    class Response:
        text="Date,Open,High,Low,Close,Volume\n2026-11-26,1,2,1,10,100\n2026-11-27,1,2,1,11,100\n"
        def raise_for_status(self):pass
    monkeypatch.setattr("equity_price_collector.requests.get",lambda *a,**k:Response())
    day,price=_stooq_daily_quote("gc.f","2026-11-26")
    assert day.isoformat()=="2026-11-27" and price==11


def test_latest_ohlcv_bar_preserves_real_ohlc_and_volume():
    from equity_price_collector import _latest_ohlcv_bar
    frame=pd.DataFrame({"Open":[10.0],"High":[10.8],"Low":[9.8],"Close":[10.5],"Volume":[150]},index=pd.to_datetime(["2026-11-27T09:10:00Z"]))
    stamp,open_price,high,low,close,volume=_latest_ohlcv_bar(frame)
    assert (open_price,high,low,close,volume)==(10.0,10.8,9.8,10.5,150)
    assert stamp.isoformat()=="2026-11-27T09:10:00+00:00"


def test_latest_ohlcv_bar_rejects_missing_or_inconsistent_ohlc():
    from equity_price_collector import _latest_ohlcv_bar
    index=pd.to_datetime(["2026-11-27T09:10:00Z"])
    assert _latest_ohlcv_bar(pd.DataFrame({"Close":[10.5]},index=index)) is None
    bad=pd.DataFrame({"Open":[10.0],"High":[9.0],"Low":[9.8],"Close":[10.5],"Volume":[150]},index=index)
    assert _latest_ohlcv_bar(bad) is None


def test_collect_appends_only_closed_ohlcv_with_real_source(monkeypatch, tmp_path):
    import csv, json
    from datetime import datetime, timezone
    from equity_price_collector import collect
    master=tmp_path/"master.csv"
    history=tmp_path/"history.jsonl"
    us_history=tmp_path/"us_history.jsonl"
    us_recent_history=tmp_path/"us_recent_history.jsonl"
    with master.open("w",newline="",encoding="utf-8") as stream:
        writer=csv.DictWriter(stream,fieldnames=["ticker","exchange","currency","universe","isin"])
        writer.writeheader();writer.writerow({"ticker":"STLAM.MI","exchange":"Borsa Italiana","currency":"EUR","universe":"FTSE MIB","isin":"NL00150001Q9"})
    premium=tmp_path/"premium.csv"
    premium.write_text("premium_name,market,master_ticker,underlying_isin\nStellantis,Italia,STLAM.MI,NL00150001Q9\n",encoding="utf-8")
    stamp=pd.Timestamp("2026-11-27T14:55:00Z")
    frame=pd.DataFrame({"Open":[10.0],"High":[10.8],"Low":[9.8],"Close":[10.5],"Volume":[150]},index=[stamp])
    monkeypatch.setattr("equity_price_collector.yf.download",lambda **kwargs: frame)
    result=collect(master,history,datetime(2026,11,27,15,0,tzinfo=timezone.utc),us_history,us_recent_history,premium)
    assert result["new_observations"]==1
    item=json.loads(history.read_text(encoding="utf-8").splitlines()[0])
    assert (item["open"],item["high"],item["low"],item["price"],item["volume"])==(10.0,10.8,9.8,10.5,150)
    assert item["interval"]=="5m" and item["source"]=="Yahoo Finance (yfinance)"
    assert not us_history.exists() and not us_recent_history.exists()
    assert result["symbols_requested"]==1 and result["us_5m_observations"]==0


def test_recent_us_cache_prunes_old_rows_and_deduplicates_by_bar(tmp_path):
    import json
    from datetime import datetime, timezone
    from equity_price_collector import _update_recent_us_history
    path=tmp_path/"recent.jsonl"
    old={"ticker":"NVDA","interval":"5m","quote_time":"2026-11-01T14:00:00+00:00","price":90}
    current={"ticker":"NVDA","interval":"5m","quote_time":"2026-11-27T14:00:00+00:00","price":100}
    path.write_text(json.dumps(old)+"\n"+json.dumps(current)+"\n",encoding="utf-8")
    replacement={"ticker":"NVDA","interval":"5m","quote_time":"2026-11-27T14:00:00+00:00","price":101}
    count=_update_recent_us_history(path,[replacement],datetime(2026,11,27,15,0,tzinfo=timezone.utc),days=14)
    rows=[json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()]
    assert count==1 and len(rows)==1 and rows[0]["price"]==101


def test_stooq_daily_fallback_uses_api_key_without_logging_it(monkeypatch):
    from equity_price_collector import _stooq_daily_quote

    class Response:
        text="Date,Open,High,Low,Close,Volume\n2026-11-27,1,2,1,11,100\n"
        def raise_for_status(self):
            return None

    captured={}
    monkeypatch.setenv("STOOQ_API_KEY","private-stooq-key")
    monkeypatch.setattr(
        "equity_price_collector.requests.get",
        lambda url, **kwargs: (captured.update(kwargs) or Response()),
    )
    day, price = _stooq_daily_quote("gc.f", "2026-11-26")
    assert day.isoformat() == "2026-11-27"
    assert price == 11
    assert captured["params"]["apikey"] == "private-stooq-key"


def test_collect_backfills_all_closed_five_minute_bars_after_delayed_run(monkeypatch, tmp_path):
    import csv, json
    from datetime import datetime, timezone
    from equity_price_collector import collect

    master=tmp_path/"master.csv"
    history=tmp_path/"history.jsonl"
    us_history=tmp_path/"us_history.jsonl"
    us_recent_history=tmp_path/"us_recent_history.jsonl"
    fields=["ticker","exchange","currency","universe","isin","quote_time","quote_date"]
    with master.open("w",newline="",encoding="utf-8") as stream:
        writer=csv.DictWriter(stream,fieldnames=fields)
        writer.writeheader()
        writer.writerow({
            "ticker":"STLAM.MI","exchange":"Borsa Italiana","currency":"EUR","universe":"FTSE MIB","isin":"NL00150001Q9",
            "quote_time":"2026-11-27T15:55:00+01:00","quote_date":"2026-11-27"
        })

    index=pd.to_datetime([
        "2026-11-27T14:55:00Z",
        "2026-11-27T15:00:00Z",
        "2026-11-27T15:05:00Z",
        "2026-11-27T15:10:00Z",
        "2026-11-27T15:15:00Z",
    ])
    frame=pd.DataFrame({
        "Open":[10.0,10.1,10.2,10.3,10.4],
        "High":[10.2,10.3,10.4,10.5,10.6],
        "Low":[9.9,10.0,10.1,10.2,10.3],
        "Close":[10.1,10.2,10.3,10.4,10.5],
        "Volume":[100,110,120,130,140],
    },index=index)
    monkeypatch.setattr("equity_price_collector.yf.download",lambda **kwargs: frame)
    premium=tmp_path/"premium.csv"
    premium.write_text("premium_name,market,master_ticker,underlying_isin\nStellantis,Italia,STLAM.MI,NL00150001Q9\n",encoding="utf-8")

    result=collect(
        master,history,
        datetime(2026,11,27,15,25,tzinfo=timezone.utc),
        us_history,us_recent_history,premium
    )
    rows=[json.loads(line) for line in history.read_text(encoding="utf-8").splitlines()]
    assert result["new_observations"]==4
    assert len(rows)==4
    assert [row["price"] for row in rows]==[10.2,10.3,10.4,10.5]
    assert all(row["interval"]=="5m" for row in rows)
    assert rows[-1]["quote_time"]=="2026-11-27T16:15:00+01:00"
    assert result["us_5m_observations"]==0 and not us_history.exists()


def test_collector_deduplicates_same_bar_by_isin_and_normalized_time(tmp_path):
    import json
    from equity_price_collector import _filter_new_unique_observations
    path = tmp_path / "history.jsonl"
    original = {
        "ticker": "STLAM.MI", "isin": "NL00150001Q9", "interval": "5m",
        "quote_time": "2026-11-27T10:00:00+01:00", "open": 10.0,
        "high": 11.0, "low": 9.0, "price": 10.5, "volume": 100,
    }
    path.write_text(json.dumps(original) + "\n", encoding="utf-8")
    same = dict(original, quote_time="2026-11-27T09:00:00+00:00")
    conflict = dict(same, price=10.6)
    later = dict(original, quote_time="2026-11-27T10:05:00+01:00")
    accepted, duplicates, conflicts = _filter_new_unique_observations(
        path, [same, conflict, later], {"STLAM.MI": "NL00150001Q9"}
    )
    assert accepted == [later]
    assert duplicates == 1
    assert conflicts == 1
