from datetime import datetime, timezone
from pathlib import Path
import pytest
from m15_acquisition import AcquisitionGateError, build_missing_history_plan, execute_missing_history_plan

def test_download_requires_explicit_function_approval(tmp_path,monkeypatch):
    monkeypatch.setenv("M15_ALLOW_PROVIDER_DOWNLOAD","YES")
    with pytest.raises(AcquisitionGateError,match="confirmation"):
        execute_missing_history_plan({"schema_version":"1.0","eligible":[]},tmp_path,confirm_downloads=False)

def test_download_requires_environment_gate(tmp_path,monkeypatch):
    monkeypatch.delenv("M15_ALLOW_PROVIDER_DOWNLOAD",raising=False)
    with pytest.raises(AcquisitionGateError,match="must_be_YES"):
        execute_missing_history_plan({"schema_version":"1.0","eligible":[]},tmp_path,confirm_downloads=True)

def test_empty_explicit_plan_stages_no_provider_calls(tmp_path,monkeypatch):
    monkeypatch.setenv("M15_ALLOW_PROVIDER_DOWNLOAD","YES")
    result=execute_missing_history_plan({"schema_version":"1.0","eligible":[]},tmp_path,
      confirm_downloads=True,now=datetime(2026,12,13,tzinfo=timezone.utc))
    assert result["status"]=="STAGED"
    assert result["completed_count"]==0 and result["mega_written"] is False

def test_explicit_download_stages_closed_m15_with_sha256(tmp_path,monkeypatch):
    import hashlib, json
    monkeypatch.setenv("M15_ALLOW_PROVIDER_DOWNLOAD","YES")
    plan={"schema_version":"1.0","catalog_sha256":"a"*64,"identity_report_sha256":"b"*64,
      "window_start_utc":"2026-12-01T00:00:00+00:00",
      "window_end_utc":"2026-12-13T00:00:00+00:00","eligible":[{
        "canonical_listing_id":"CANON-L1","market_fabric_listing_id":"MF-L1",
        "ticker":"AAA","market_fabric_instrument_id":"I1","provider_name":"TradingView",
        "provider_symbol":"MIL:AAA","tradingview_symbol":"MIL:AAA"}]}
    def fake_fetch(identity,*,start_utc,end_utc):
        return {"provider":"tradingview-sdk","provider_version":"0.5.0","timeframe":"15m",
          "all_bars_closed":True,"provider_symbol":"MIL:AAA","tradingview_symbol":"MIL:AAA",
          "bars":[{"bar_open_time_utc":"2026-12-12T09:00:00+00:00",
            "bar_close_time_utc":"2026-12-12T09:15:00+00:00",
            "open":10,"high":12,"low":9,"close":11,"volume":100,"closed":True}]}
    result=execute_missing_history_plan(plan,tmp_path,confirm_downloads=True,
      fetcher=fake_fetch,now=datetime(2026,12,13,tzinfo=timezone.utc))
    assert result["status"]=="STAGED" and result["completed_count"]==1
    row=result["completed"][0]
    object_path=Path(result["run_directory"])/row["object_name"]
    assert hashlib.sha256(object_path.read_bytes()).hexdigest()==row["content_sha256"]
    assert row["interval_start_utc"]=="2026-12-12T09:00:00+00:00"

def test_explicit_download_stages_content_addressed_object_without_mega(tmp_path,monkeypatch):
    from datetime import timedelta
    monkeypatch.setenv("M15_ALLOW_PROVIDER_DOWNLOAD","YES")
    start=datetime(2026,12,1,tzinfo=timezone.utc); end=start+timedelta(days=1)
    bars=[{"bar_open_time_utc":"2026-12-01T09:00:00+00:00",
           "bar_close_time_utc":"2026-12-01T09:15:00+00:00","open":10,"high":12,"low":9,
           "close":11,"volume":100,"closed":True}]
    def fake_fetch(identity,**kwargs):
        return {"provider":"tradingview-sdk","provider_version":"0.5.0",
          "tradingview_symbol":"MIL:AAA","timeframe":"15m",
          "provider_symbol":"MIL:AAA","all_bars_closed":True,"bars":bars}
    plan={"schema_version":"1.0","catalog_sha256":"a"*64,"identity_report_sha256":"b"*64,
      "window_start_utc":start.isoformat(),
      "window_end_utc":end.isoformat(),"eligible":[{"canonical_listing_id":"CANON-L1","ticker":"AAA","provider_name":"TradingView",
      "market_fabric_instrument_id":"I1","market_fabric_listing_id":"MF1",
      "provider_symbol":"MIL:AAA","tradingview_symbol":"MIL:AAA"}]}
    out=execute_missing_history_plan(plan,tmp_path,confirm_downloads=True,fetcher=fake_fetch,
      now=datetime(2026,12,13,tzinfo=timezone.utc))
    assert out["completed_count"]==1 and out["failed_count"]==0
    row=out["completed"][0]
    assert row["object_name"].startswith("objects/M15/MF1/")
    assert row["manifest_sha256"] and row["content_sha256"]
    assert out["mega_written"] is False and out["market_fabric_written"] is False

def test_m15_staging_resumes_without_refetching_completed_listing(tmp_path,monkeypatch):
    monkeypatch.setenv("M15_ALLOW_PROVIDER_DOWNLOAD","YES")
    plan={"schema_version":"1.0","catalog_sha256":"a"*64,"identity_report_sha256":"b"*64,
      "window_start_utc":"2026-12-01T00:00:00+00:00","window_end_utc":"2026-12-13T00:00:00+00:00",
      "eligible":[{"canonical_listing_id":"CANON-L1","market_fabric_listing_id":"MF-L1",
        "ticker":"AAA","market_fabric_instrument_id":"I1","provider_name":"TradingView",
        "provider_symbol":"MIL:AAA","tradingview_symbol":"MIL:AAA"}]}
    calls={"n":0}
    def fake_fetch(identity,*,start_utc,end_utc):
        calls["n"]+=1
        return {"provider":"tradingview-sdk","provider_version":"0.5.0","timeframe":"15m",
          "all_bars_closed":True,"provider_symbol":"MIL:AAA","tradingview_symbol":"MIL:AAA",
          "bars":[{"bar_open_time_utc":"2026-12-12T09:00:00+00:00",
            "bar_close_time_utc":"2026-12-12T09:15:00+00:00",
            "open":10,"high":12,"low":9,"close":11,"volume":100,"closed":True}]}
    now=datetime(2026,12,13,tzinfo=timezone.utc)
    first=execute_missing_history_plan(plan,tmp_path,confirm_downloads=True,fetcher=fake_fetch,now=now)
    second=execute_missing_history_plan(plan,tmp_path,confirm_downloads=True,fetcher=fake_fetch,now=now)
    assert first["run_directory"]==second["run_directory"]
    assert calls["n"]==1
    assert second["resumed_count"]==1 and second["completed_count"]==1


def test_missing_history_plan_defaults_to_2026_01_02_for_all_verified_listings(tmp_path,monkeypatch):
    import json
    import m15_acquisition
    identity={
      "canonical_listing_id":"CANON-L1","status":"VERIFIED","ticker":"AAA",
      "market_fabric_instrument_id":"I1","market_fabric_listing_id":"MF1",
      "provider_name":"TradingView","provider_symbol":"MIL:AAA","tradingview_symbol":"MIL:AAA",
    }
    observed={}
    def fake_inspect(catalog_path,report_path,database_path,*,as_of_utc=None,window_start_utc=None):
        observed["window_start_utc"]=window_start_utc
        return {
          "catalog_sha256":"a"*64,"identity_report_sha256":"b"*64,
          "window_start_utc":window_start_utc.isoformat(),
          "window_end_utc":"2026-12-13T00:00:00+00:00",
          "verified_identity_count":1,"unresolved_identity_count":0,
          "pending_identity_count":0,"non_verified_identity_count":0,
          "coverage":[{"canonical_listing_id":"CANON-L1","status":"NO_REGISTERED_M15_PARTITION"}],
        }
    monkeypatch.setattr(m15_acquisition,"inspect_identity_and_coverage",fake_inspect)
    report=tmp_path/"identity.json"
    report.write_text(json.dumps({"records":[identity]}),encoding="utf-8")
    plan=build_missing_history_plan("catalog.csv",report,"fabric.sqlite",
      as_of_utc=datetime(2026,12,13,tzinfo=timezone.utc))
    assert observed["window_start_utc"]==datetime(2026,8,16,tzinfo=timezone.utc)
    assert plan["window_start_utc"]=="2026-08-16T00:00:00+00:00"
    assert plan["eligible_listing_count"]==1
