import json, sqlite3, hashlib
from datetime import datetime, timezone
import pytest
from m15_market_fabric_bootstrap import bootstrap_market_fabric
from m15_manifest_import import ManifestImportError, import_verified_m15_manifest

def setup(tmp_path,monkeypatch):
    monkeypatch.setenv("M15_ALLOW_DB_CREATE","YES")
    db=tmp_path/"fabric.sqlite"; bootstrap_market_fabric(db,confirm_create=True)
    c=sqlite3.connect(db)
    c.execute("INSERT INTO instruments(instrument_id,instrument_name,asset_class,source_name,quality_status,recorded_at) VALUES(?,?,?,?,?,?)",
      ("I1","Title","EQUITY","Exchange","VERIFIED","2026-12-13T00:00:00Z"))
    c.execute("INSERT INTO listings(listing_id,instrument_id,ticker,market_name,provider_name,provider_symbol,tradingview_symbol,source_name,quality_status,recorded_at) VALUES(?,?,?,?,?,?,?,?,?,?)",
      ("MF1","I1","AAA","Milan","tradingview-sdk","MIL:AAA","MIL:AAA","Exchange","VERIFIED","2026-12-13T00:00:00Z"))
    c.commit();c.close()
    core={"manifest_type":"M15_OHLCV","schema_version":"1.0","source_name":"tradingview-sdk","source_url":None,
      "listing_id":"MF1","timeframe":"15m","interval_start_utc":"2026-12-01T09:00:00+00:00",
      "interval_end_utc":"2026-12-01T09:15:00+00:00","record_count":1,"byte_size":123,
      "object_path":"mega:DATA/SIMULAZIONARIO_EVIDENZE_CERTIFICATE/run/obj.csv.gz",
      "content_sha256":"a"*64,"run_id":"m15-run"}
    mf=hashlib.sha256(json.dumps(core,sort_keys=True,separators=(",",":")).encode()).hexdigest()
    item={"listing_id":"CANON-L1","market_fabric_listing_id":"MF1","ticker":"AAA","provider":"tradingview-sdk",
      "provider_name":"tradingview-sdk",
      "provider_symbol":"MIL:AAA","tradingview_symbol":"MIL:AAA","timeframe":"15m",
      "interval_start_utc":core["interval_start_utc"],"interval_end_utc":core["interval_end_utc"],
      "row_count":1,"byte_size":123,"content_sha256":"a"*64,"remote_readback_sha256":"a"*64,
      "remote_object_path":core["object_path"],"market_fabric_manifest_sha256":mf,"verification_status":"VERIFIED"}
    path=tmp_path/"remote_verified_manifest.json"
    path.write_text(json.dumps({"schema_version":"1.0","run_id":"m15-run",
      "remote_root":"mega:DATA/SIMULAZIONARIO_EVIDENZE_CERTIFICATE","readback_verified":True,"objects":[item]}))
    return db,path

def readback_for(path):
    item=json.loads(path.read_text())["objects"][0]
    return {"status":"PASS","object_count":1,"objects":[{"object_path":item["remote_object_path"],
      "content_sha256":item["content_sha256"],"byte_size":item["byte_size"],"status":"BYTE_VERIFIED"}]}

def test_manifest_import_requires_explicit_gates(tmp_path,monkeypatch):
    db,path=setup(tmp_path,monkeypatch);monkeypatch.delenv("M15_ALLOW_MANIFEST_IMPORT",raising=False)
    evidence=readback_for(path)
    with pytest.raises(ManifestImportError,match="confirmation"):
        import_verified_m15_manifest(path,db,readback_evidence=evidence,confirm_import=False)
    monkeypatch.setenv("M15_ALLOW_MANIFEST_IMPORT","YES")
    monkeypatch.delenv("M15_ALLOW_MARKET_FABRIC_WRITE",raising=False)
    with pytest.raises(ManifestImportError,match="MARKET_FABRIC_WRITE"):
        import_verified_m15_manifest(path,db,readback_evidence=evidence,confirm_import=True)

def test_manifest_import_inserts_append_only_metadata(tmp_path,monkeypatch):
    db,path=setup(tmp_path,monkeypatch);monkeypatch.setenv("M15_ALLOW_MANIFEST_IMPORT","YES")
    monkeypatch.setenv("M15_ALLOW_MARKET_FABRIC_WRITE","YES")
    result=import_verified_m15_manifest(path,db,readback_evidence=readback_for(path),confirm_import=True,now=datetime(2026,12,13,tzinfo=timezone.utc))
    assert result["inserted_manifests"]==1 and result["inserted_partitions"]==1
    assert result["remote_objects_modified"] is False
    c=sqlite3.connect(db)
    assert c.execute("SELECT verification_status FROM data_manifests").fetchone()[0]=="VERIFIED"
    assert c.execute("SELECT quality_status FROM market_data_partitions").fetchone()[0]=="VERIFIED"
    c.close()

def test_manifest_import_is_idempotent(tmp_path,monkeypatch):
    db,path=setup(tmp_path,monkeypatch);monkeypatch.setenv("M15_ALLOW_MANIFEST_IMPORT","YES")
    monkeypatch.setenv("M15_ALLOW_MARKET_FABRIC_WRITE","YES")
    evidence=readback_for(path)
    now=datetime(2026,12,13,tzinfo=timezone.utc)
    first=import_verified_m15_manifest(path,db,readback_evidence=evidence,confirm_import=True,now=now)
    second=import_verified_m15_manifest(path,db,readback_evidence=evidence,confirm_import=True,now=datetime(2026,12,14,tzinfo=timezone.utc))
    assert first["inserted_manifests"]==1
    assert second["inserted_manifests"]==0 and second["already_present_manifests"]==1
    assert second["inserted_partitions"]==0 and second["already_present_partitions"]==1

def test_manifest_import_rejects_mismatched_remote_readback(tmp_path,monkeypatch):
    db,path=setup(tmp_path,monkeypatch);monkeypatch.setenv("M15_ALLOW_MANIFEST_IMPORT","YES")
    monkeypatch.setenv("M15_ALLOW_MARKET_FABRIC_WRITE","YES")
    payload=json.loads(path.read_text());payload["objects"][0]["remote_readback_sha256"]="b"*64
    path.write_text(json.dumps(payload))
    with pytest.raises(ManifestImportError,match="remote_object_sha256_not_verified"):
        import_verified_m15_manifest(path,db,readback_evidence=readback_for(path),confirm_import=True)
