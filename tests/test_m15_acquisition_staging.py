import gzip, hashlib, json
import pytest
from m15_acquisition_staging import StagingError, stage_new_m15_bars

def bars():
    return [{"timestamp_utc":"2026-12-01T09:00:00+00:00","open":10,"high":12,"low":9,"close":11,"volume":100},
            {"timestamp_utc":"2026-12-01T09:15:00+00:00","open":11,"high":13,"low":10,"close":12,"volume":120}]

def test_staging_is_content_addressed_and_append_only(tmp_path):
    first=stage_new_m15_bars(listing_id="L1",provider_symbol="MIL:AAA",bars=bars(),
      staging_root=tmp_path,run_id="run-1")
    assert first["status"]=="STAGED" and first["mega_uploaded"] is False
    assert first["interval_end_utc"]=="2026-12-01T09:30:00+00:00"
    raw=(tmp_path/"objects"/"M15"/"L1"/(first["content_sha256"]+".csv.gz")).read_bytes()
    assert hashlib.sha256(raw).hexdigest()==first["content_sha256"]
    assert "timestamp_utc,open,high,low,close,volume,session_id" in gzip.decompress(raw).decode()

def test_existing_identical_bars_are_skipped(tmp_path):
    existing={"2026-12-01T09:00:00+00:00":[10,12,9,11,100]}
    out=stage_new_m15_bars(listing_id="L1",provider_symbol="MIL:AAA",bars=bars(),
      staging_root=tmp_path,run_id="run-2",existing_bars=existing)
    assert out["new_bar_count"]==1 and out["duplicate_count"]==1

def test_conflicting_historical_bar_blocks_without_write(tmp_path):
    existing={"2026-12-01T09:00:00+00:00":[10,12,9,10.5,100]}
    with pytest.raises(StagingError,match="historical_bar_conflict"):
        stage_new_m15_bars(listing_id="L1",provider_symbol="MIL:AAA",bars=bars(),
          staging_root=tmp_path,run_id="run-3",existing_bars=existing)
    assert not (tmp_path/"objects").exists()

def test_same_content_reuses_existing_object_without_overwrite(tmp_path):
    first=stage_new_m15_bars(listing_id="L1",provider_symbol="MIL:AAA",bars=bars(),staging_root=tmp_path,run_id="run-4")
    second=stage_new_m15_bars(listing_id="L1",provider_symbol="MIL:AAA",bars=bars(),staging_root=tmp_path,run_id="run-4")
    assert second["status"]=="ALREADY_STAGED" and second["written"] is False
