from datetime import datetime,timezone
from price_status import build_price_status,format_price_status

def test_status_reports_coverage_and_missing_isin(tmp_path):
    master=tmp_path/"master.csv"
    master.write_text("ticker,isin,company,exchange,currency,universe,isin_status,last_price,quote_date,quote_source,quote_kind,change_pct,quote_time,captured_at\nAAA.MI,IT0000000001,A,Borsa Italiana,EUR,FTSE MIB,verified,10,2026-11-27,Borsa,5m,0,2026-11-27T09:00:00+01:00,2026-11-27T08:00:00+00:00\nBBB.MI,,B,Borsa Italiana,EUR,FTSE Italia Mid Cap,pending,2,2026-11-26,Borsa,close,0,,,\nCCC,US0000000001,C,NASDAQ,USD,NASDAQ100,verified,20,2026-11-27,Yahoo,5m,0,,,\nDJI,,Dow Jones,NYSE,USD,INDEX,not_applicable,50182.95,2026-11-25,Yahoo,daily_close,0.33,,,\nGOLD,,Gold,COMEX,USD,COMMODITY,not_applicable,,,,,,,,\n",encoding="utf-8")
    report=build_price_status(master,tmp_path/"history.jsonl",datetime(2026,11,27,8,5,tzinfo=timezone.utc))
    assert report["groups"]["FTSE MIB"]["priced"]==1
    assert report["groups"]["FTSE Italia Mid Cap"]["isin_missing"]==1
    assert report["groups"]["USA"]["total"]==1
    assert report["groups"]["INDICI"]["priced"]==1
    assert report["groups"]["MATERIE PRIME"]["total"]==1
    assert "MATERIE PRIME: 0/1 prezzi" in format_price_status(report)
