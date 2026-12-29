import csv,gzip,hashlib,json
from datetime import datetime,timezone
from pathlib import Path
import pytest
from m15_calendar_validation import CalendarValidationError,validate_historical_calendar_coverage

def setup(tmp_path):
    root=tmp_path/"readback";root.mkdir()
    obj=root/"objects"/"M15"/"MF0"/"obj.csv.gz";obj.parent.mkdir(parents=True)
    import pandas as pd
    frame=pd.DataFrame({"timestamp_utc":["2026-12-01T09:00:00+00:00","2026-12-01T09:15:00+00:00"],
      "open":[1,1],"high":[1,1],"low":[1,1],"close":[1,1],"volume":[1,1],
      "session_id":["2026-12-01","2026-12-01"],"is_closed":[True,True]})
    frame.to_csv(obj,index=False,compression="gzip")
    manifest={"schema_version":"1.0","readback_verified":True,"calendar_completeness_verified":False,
      "objects":[{"listing_id":"L0","market_fabric_listing_id":"MF0","calendar_key":"XMIL",
        "object_name":"objects/M15/MF0/obj.csv.gz","verification_status":"VERIFIED"}],
      "coverage_spans":{"L0":{}}}
    mp=root/"remote_verified_manifest.json";mp.write_text(json.dumps(manifest))
    cal=tmp_path/"calendar.csv"
    # Historical window starts on 2026-01-02; include every date as CLOSED,
    # with one OPEN session on 2026-12-01.
    fields=["calendar_key","calendar_date","session_id","open_utc","close_utc","status","source","source_url","source_sha256","checked_at_utc"]
    with cal.open("w",newline="") as f:
        w=csv.DictWriter(f,fieldnames=fields);w.writeheader()
        for day in pd.date_range("2026-01-02","2026-12-01",freq="D"):
            d=day.strftime("%Y-%m-%d")
            if d=="2026-12-01":
                w.writerow({"calendar_key":"XMIL","calendar_date":d,"session_id":"S1","open_utc":d+"T09:00:00+00:00",
                  "close_utc":d+"T09:30:00+00:00","status":"OPEN","source":"official","source_url":"https://exchange.example/cal",
                  "source_sha256":"a"*64,"checked_at_utc":"2026-12-01T00:00:00Z"})
            else:
                w.writerow({"calendar_key":"XMIL","calendar_date":d,"status":"CLOSED","source":"official",
                  "source_url":"https://exchange.example/cal","source_sha256":"a"*64,"checked_at_utc":"2026-12-01T00:00:00Z"})
    return mp,cal

def test_calendar_validation_accepts_exact_closed_m15_bars(tmp_path):
    mp,cal=setup(tmp_path)
    import os
    os.environ["M15_ALLOW_CALENDAR_VALIDATION"]="YES"
    out=validate_historical_calendar_coverage(mp,cal,confirm_validation=True,now=datetime(2026,12,1,9,30,tzinfo=timezone.utc))
    assert out["status"]=="PASS" and out["calendar_completeness_verified"] is True
    assert out["expected_bars"]==2 and out["actual_bars"]==2

def test_calendar_validation_blocks_missing_bar(tmp_path):
    mp,cal=setup(tmp_path)
    import os
    os.environ["M15_ALLOW_CALENDAR_VALIDATION"]="YES"
    import pandas as pd
    root=mp.parent/"objects"/"M15"/"MF0"/"obj.csv.gz"
    pd.DataFrame({"timestamp_utc":["2026-12-01T09:00:00+00:00"],"is_closed":[True]}).to_csv(root,index=False,compression="gzip")
    with pytest.raises(CalendarValidationError,match="COVERAGE_MISMATCH"):
        validate_historical_calendar_coverage(mp,cal,confirm_validation=True,now=datetime(2026,12,1,9,30,tzinfo=timezone.utc))


def test_calendar_validation_accepts_explicit_2026_01_02_historical_start(tmp_path,monkeypatch):
    mp,cal=setup(tmp_path)
    monkeypatch.setenv("M15_ALLOW_CALENDAR_VALIDATION","YES")
    out=validate_historical_calendar_coverage(
        mp,cal,confirm_validation=True,
        now=datetime(2026,12,1,9,30,tzinfo=timezone.utc),
        window_start_utc=datetime(2026,1,2,tzinfo=timezone.utc))
    assert out["status"]=="PASS"
    assert out["window_start_utc"]=="2026-01-02T00:00:00+00:00"
    assert out["calendar_completeness_verified"] is True
