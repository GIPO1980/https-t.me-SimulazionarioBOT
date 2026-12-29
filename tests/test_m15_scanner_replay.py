from datetime import datetime, timedelta, timezone
import csv, gzip, hashlib, json
import pandas as pd
import pytest

UTC=timezone.utc

def frame(n=140):
    idx=pd.date_range("2026-11-01",periods=n,freq="15min",tz="UTC")
    base=pd.Series(range(n),index=idx,dtype=float)*0.02+100
    return pd.DataFrame({"Open":base,"High":base+0.4,"Low":base-0.4,"Close":base+0.1,
                         "Volume":[1000.0]*n,"Session_Id":[x.date().isoformat() for x in idx]},index=idx)

def test_replay_runs_all_nine_families_without_future_outcomes():
    d=frame()
    out=replay_m15_frame(d,listing_id="MF1",data_manifest_sha256="a"*64,
       as_of_utc=d.index[-1]+timedelta(minutes=15))
    assert tuple(out["scanner_counts"])==SCANNER_IDS
    assert out["lookahead_used"] is False and out["future_outcomes_loaded"] is False
    assert all(x["lookahead_used"] is False for x in out["events"])

def test_future_bars_cannot_change_prior_replay():
    d=frame(150); cutoff=d.index[119]+timedelta(minutes=15)
    prior=replay_m15_frame(d.iloc[:120],listing_id="MF1",data_manifest_sha256="a"*64,as_of_utc=cutoff)
    with_future=replay_m15_frame(d,listing_id="MF1",data_manifest_sha256="a"*64,as_of_utc=cutoff)
    assert prior["events"]==with_future["events"]

def test_gap_is_not_run_without_session_calendar():
    d=frame().drop(columns=["Session_Id"])
    out=replay_m15_frame(d,listing_id="MF1",data_manifest_sha256="a"*64,
       as_of_utc=d.index[-1]+timedelta(minutes=15))
    assert out["scanner_counts"]["GAP"]["NOT_RUN"]>0

def test_invalid_manifest_is_rejected():
    d=frame()
    with pytest.raises(ScannerReplayError,match="manifest"):
        replay_m15_frame(d,listing_id="MF1",data_manifest_sha256="bad",
           as_of_utc=d.index[-1]+timedelta(minutes=15))

def test_append_only_event_ledger_deduplicates_without_overwrite(tmp_path):
    d=frame(); out=replay_m15_frame(d,listing_id="MF1",data_manifest_sha256="a"*64,
      as_of_utc=d.index[-1]+timedelta(minutes=15))
    path=tmp_path/"events.jsonl"
    first=append_first_detections(out["events"],path)
    before=path.read_bytes() if path.exists() else b""
    second=append_first_detections(out["events"],path)
    assert second["appended"]==0
    assert (path.read_bytes() if path.exists() else b"")==before

def test_verified_remote_manifest_replays_local_bytes_and_marks_gap_not_run(tmp_path):
    import io
    d=frame(140).drop(columns=["Session_Id"])
    buffer=io.StringIO(newline="")
    writer=csv.writer(buffer,lineterminator="\\n")
    writer.writerow(["timestamp_utc","open","high","low","close","volume"])
    for stamp,row in d.iterrows():
        writer.writerow([stamp.isoformat(),row.Open,row.High,row.Low,row.Close,row.Volume])
    raw=gzip.compress(buffer.getvalue().encode(),mtime=0)
    digest=hashlib.sha256(raw).hexdigest()
    object_name="objects/M15/MF1/"+digest+".csv.gz"
    target=tmp_path/object_name
    target.parent.mkdir(parents=True)
    target.write_bytes(raw)
    manifest={"schema_version":"1.0","readback_verified":True,"remote_root":"mega:DATA/SIMULAZIONARIO_EVIDENZE_CERTIFICATE",
      "objects":[{"listing_id":"CANON-L1","market_fabric_listing_id":"MF1",
        "object_name":object_name,"remote_object_path":"mega:DATA/SIMULAZIONARIO_EVIDENZE_CERTIFICATE/run/"+object_name,
        "content_sha256":digest,"remote_readback_sha256":digest,"manifest_sha256":"a"*64,
        "verification_status":"VERIFIED","timeframe":"15m"}]}
    manifest_path=tmp_path/"remote_verified_manifest.json"
    manifest_path.write_text(json.dumps(manifest))
    out=replay_verified_manifest(manifest_path,tmp_path/"events.jsonl",
      as_of_utc=d.index[-1]+timedelta(minutes=15))
    assert out["object_count"]==1
    assert out["lookahead_used"] is False and out["future_outcomes_loaded"] is False
    assert out["gap_not_run_listings"]==["MF1"]
