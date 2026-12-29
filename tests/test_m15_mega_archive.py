import os, json, hashlib, subprocess
from pathlib import Path
import pytest
from m15_mega_archive import ArchiveGateError, publish_and_verify_staged_run

def test_archive_requires_explicit_mega_permission(tmp_path,monkeypatch):
    monkeypatch.delenv("M15_ALLOW_MEGA_UPLOAD",raising=False)
    with pytest.raises(ArchiveGateError,match="must_be_YES"):
        publish_and_verify_staged_run(tmp_path)

def test_archive_rejects_empty_manifest_even_with_permission(tmp_path,monkeypatch):
    monkeypatch.setenv("M15_ALLOW_MEGA_UPLOAD","YES")
    (tmp_path/"staged_manifest.jsonl").write_text("")
    with pytest.raises(ArchiveGateError,match="empty"):
        publish_and_verify_staged_run(tmp_path)

def test_archive_rejects_local_hash_mismatch_before_upload(tmp_path,monkeypatch):
    monkeypatch.setenv("M15_ALLOW_MEGA_UPLOAD","YES")
    data=b"real-data"; (tmp_path/"L1.csv.gz").write_bytes(data)
    row={"listing_id":"CANON-L1","market_fabric_listing_id":"MF1",
      "object_name":"L1.csv.gz","byte_size":len(data),"content_sha256":"0"*64,
      "catalog_sha256":"a"*64,"identity_report_sha256":"b"*64,
      "provider":"tradingview-sdk","interval_start_utc":"2026-12-01T00:00:00+00:00",
      "interval_end_utc":"2026-12-02T00:00:00+00:00","row_count":96,
      "timeframe":"15m","manifest_sha256":"c"*64}
    (tmp_path/"staged_manifest.jsonl").write_text(json.dumps(row)+"\n")
    calls=[]
    def runner(args,**kwargs):
        calls.append(args)
        return subprocess.CompletedProcess(args,0,"[]","")
    with pytest.raises(ArchiveGateError,match="local_staged_sha256_mismatch"):
        publish_and_verify_staged_run(tmp_path,runner=runner)
    assert calls==[]
