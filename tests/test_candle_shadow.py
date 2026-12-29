import pandas as pd
from candle_engine import detect_candles
from candle_shadow import evaluate_and_record_candle_outcome, record_candle_detection
from candle_outcomes import CandleOutcomePolicy

def test_candle_detection_records_closed_bar_not_open_timestamp(tmp_path):
    idx=pd.date_range("2026-12-01T09:30:00Z",periods=21,freq="15min")
    rows=[];price=110.0
    for _ in range(20):
        nxt=price-.5;rows.append([price,price+.1,nxt-.1,nxt,1000]);price=nxt
    rows.append([price-.2,price+.1,price-1.4,price,1500])
    frame=pd.DataFrame(rows,index=idx,columns=["Open","High","Low","Close","Volume"])
    result=detect_candles(frame,timeframe="15min",as_of=idx[-1]+pd.Timedelta(minutes=15))
    assert any(e["event_code"]=="HAMMER" for e in result["events"])
    count=record_candle_detection(result,listing={"listing_id":"AAA|XMIL","ticker":"AAA","mic":"XMIL","currency":"EUR"},root=tmp_path)
    assert count==len(result["events"])
    saved=read_verified(scanner_paths(tmp_path,"CANDLE")["events_file"])
    assert saved[0]["bar_close_time"]==(idx[-1].tz_convert("UTC") + pd.Timedelta(minutes=15)).isoformat()
    assert saved[0]["scanner_id"]=="CANDLE"
    assert saved[0]["reference_close"] == result["events"][0]["reference_close"]

def test_candle_shadow_end_to_end_event_outcome_and_stats(tmp_path):
    idx=pd.date_range("2026-12-01T09:30:00Z",periods=21,freq="15min")
    rows=[];price=110.0
    for _ in range(20):
        nxt=price-.5;rows.append([price,price+.1,nxt-.1,nxt,1000]);price=nxt
    rows.append([price-.2,price+.1,price-1.4,price,1500])
    frame=pd.DataFrame(rows,index=idx,columns=["Open","High","Low","Close","Volume"])
    result=detect_candles(frame,timeframe="15min",as_of=idx[-1]+pd.Timedelta(minutes=15))
    record_candle_detection(result,listing={"listing_id":"AAA|XMIL","ticker":"AAA","mic":"XMIL","currency":"EUR"},root=tmp_path)
    event=read_verified(scanner_paths(tmp_path,"CANDLE")["events_file"])[0]
    entry=event["reference_close"]
    future=[
        {"bar_close_time":"2026-12-01T15:00:00Z","open":entry,"high":entry*1.02,
         "low":entry*.995,"close":entry*1.01,"closed":True},
        {"bar_close_time":"2026-12-01T15:15:00Z","open":entry*1.01,"high":entry*1.02,
         "low":entry*.995,"close":entry*1.015,"closed":True},
    ]
    outcome=evaluate_and_record_candle_outcome(event,future,root=tmp_path,
        policy=CandleOutcomePolicy(horizon_bars=2,target_pct=1.0,stop_pct=0.75),
        evaluated_at="2026-12-01T15:15:00Z",source="HISTORICAL_ARCHIVE_CERTIFIED",
        source_manifest_sha256="b"*64)
    assert outcome["status"]=="TARGET_FIRST"
    saved=read_verified(scanner_paths(tmp_path,"CANDLE")["outcomes_file"])
    assert saved[0]["event_id"]==event["event_id"]
    report=refresh_statistics(tmp_path,"CANDLE")
    assert report["overall"]["confirmed"]==1
    assert report["overall"]["matured_directional_denominator"]==1
