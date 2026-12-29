import gzip, hashlib, json
from datetime import timedelta
import pandas as pd

def test_verified_manifest_loader_replays_only_hash_matched_closed_bars(tmp_path):
    idx=pd.date_range("2026-12-01",periods=140,freq="15min",tz="UTC")
    base=pd.Series(range(140),index=idx,dtype=float)*0.02+100
    frame=pd.DataFrame({"timestamp_utc":idx.astype(str),
      "open":base.values,"high":base.values+0.4,"low":base.values-0.4,"close":base.values+0.1,
      "volume":[1000.0]*140,"session_id":[x.date().isoformat() for x in idx],"closed":[True]*140})
    path=tmp_path/"L1.csv.gz"
    with path.open("wb") as raw:
        with gzip.GzipFile(fileobj=raw,mode="wb",mtime=0) as out:
            out.write(frame.to_csv(index=False).encode())
    digest=hashlib.sha256(path.read_bytes()).hexdigest()
    item={"listing_id":"CANON-L1","market_fabric_listing_id":"MF1","object_name":"L1.csv.gz",
      "content_sha256":digest,"remote_readback_sha256":digest,"remote_object_path":"mega:DATA/SIMULAZIONARIO_EVIDENZE_CERTIFICATE/run/L1.csv.gz",
      "verification_status":"VERIFIED","manifest_sha256":"a"*64,"row_count":140,"byte_size":path.stat().st_size,"calendar_key":"XMIL",
      "interval_start_utc":idx[0].isoformat(),
      "interval_end_utc":(idx[-1]+timedelta(minutes=15)).isoformat(),"timeframe":"15m"}
    core={"manifest_type":"M15_OHLCV","schema_version":"1.0","source_name":"tradingview-sdk","source_url":None,
      "listing_id":"MF1","timeframe":"15m","interval_start_utc":item["interval_start_utc"],
      "interval_end_utc":item["interval_end_utc"],"record_count":140,"byte_size":path.stat().st_size,
      "object_path":item["remote_object_path"],"content_sha256":digest,"run_id":"run"}
    item["market_fabric_manifest_sha256"]=hashlib.sha256(json.dumps(core,sort_keys=True,separators=(",",":")).encode()).hexdigest()
    manifest=tmp_path/"remote_verified_manifest.json"
    manifest.write_text(json.dumps({"schema_version":"1.0","run_id":"run","readback_verified":True,
      "calendar_completeness_verified":True,"calendar_sha256":"e"*64,
      "window_start_utc":idx[0].isoformat(),"window_end_utc":(idx[-1]+timedelta(minutes=15)).isoformat(),
      "calendar_window_start_utc":idx[0].isoformat(),"calendar_window_end_utc":(idx[-1]+timedelta(minutes=15)).isoformat(),
      "coverage_spans":{"CANON-L1":{"partition_count":1}},"objects":[item]}))
    result=replay_verified_manifest(manifest,tmp_path/"events.jsonl",
      as_of_utc=idx[-1]+timedelta(minutes=15))
    assert result["status"]=="REPLAYED" and result["object_count"]==1
    assert result["replayed_listing_ids"]==["MF1"]
    assert result["lookahead_used"] is False
