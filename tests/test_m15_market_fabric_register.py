import csv,hashlib,json
from datetime import datetime,timezone
import pytest
from m15_market_fabric_bootstrap import bootstrap_market_fabric
from m15_identity_import import import_verified_identities
from m15_market_fabric_register import MarketFabricRegisterError,register_verified_m15_objects

def setup(tmp_path,monkeypatch):
    monkeypatch.setenv("M15_ALLOW_DB_CREATE","YES")
    db=tmp_path/"fabric.sqlite";bootstrap_market_fabric(db,confirm_create=True)
    cat=tmp_path/"catalog.csv"
    with cat.open("w",newline="") as f:
        w=csv.DictWriter(f,fieldnames=["listing_id","ticker","isin","mic","currency"]);w.writeheader()
        for i in range(212):w.writerow({"listing_id":f"L{i}","ticker":f"T{i}","isin":f"ISIN{i}","mic":"XMIL","currency":"EUR"})
    digest=hashlib.sha256(cat.read_bytes()).hexdigest()
    rec={"canonical_listing_id":"L0","status":"VERIFIED","identity_class":"EQUITY",
      "market_fabric_instrument_id":"I0","market_fabric_listing_id":"MF0","instrument_name":"Title 0",
      "ticker":"T0","isin":"ISIN0","mic":"XMIL","currency":"EUR","market_name":"Milan","calendar_key":"XMIL",
      "provider_name":"TradingView","provider_symbol":"MIL:T0","tradingview_symbol":"MIL:T0",
      "instrument_kind":"CASH","evidence":[{"source":"exchange","source_url":"https://exchange.example/T0",
      "source_sha256":"a"*64,"reference":"T0","checked_at_utc":"2026-12-13T00:00:00Z"}]}
    records=[rec]+[{"canonical_listing_id":f"L{i}","status":"PENDING"} for i in range(1,212)]
    report=tmp_path/"identity.json";report.write_text(json.dumps({"schema_version":"1.0","catalog_sha256":digest,"records":records}))
    monkeypatch.setenv("M15_ALLOW_IDENTITY_IMPORT","YES")
    import_verified_identities(cat,report,db,confirm_import=True,now=datetime(2026,12,13,tzinfo=timezone.utc))
    content_sha="b"*64; remote="mega:DATA/SIMULAZIONARIO_EVIDENZE_CERTIFICATE/run/objects/M15/MF0/x.csv.gz"
    core={"manifest_type":"M15_OHLCV","schema_version":"1.0","source_name":"tradingview-sdk","source_url":None,
      "listing_id":"MF0","timeframe":"15m","interval_start_utc":"2026-12-01T09:00:00+00:00",
      "interval_end_utc":"2026-12-01T09:15:00+00:00","record_count":1,"byte_size":123,
      "object_path":remote,"content_sha256":content_sha,"run_id":"run"}
    mf=hashlib.sha256(json.dumps(core,sort_keys=True,separators=(",",":")).encode()).hexdigest()
    item={**core,"listing_id":"L0","market_fabric_listing_id":"MF0","ticker":"T0","provider_name":"TradingView","provider":"tradingview-sdk",
      "provider_symbol":"MIL:T0","tradingview_symbol":"MIL:T0","row_count":1,"content_sha256":content_sha,
      "byte_size":123,"staged_at_utc":"2026-12-01T09:15:00+00:00","remote_object_path":remote,
      "remote_readback_sha256":content_sha,"verification_status":"VERIFIED","market_fabric_manifest_sha256":mf}
    manifest=tmp_path/"remote_verified_manifest.json"
    manifest.write_text(json.dumps({"schema_version":"1.0","run_id":"run","readback_verified":True,"objects":[item]}))
    return db,manifest

def readback_for(manifest):
    obj=json.loads(manifest.read_text())["objects"][0]
    return {"status":"PASS","object_count":1,"objects":[{"object_path":obj["remote_object_path"],
      "content_sha256":obj["content_sha256"],"byte_size":obj["byte_size"],"status":"BYTE_VERIFIED"}]}

def test_registration_requires_two_explicit_gates(tmp_path,monkeypatch):
    db,manifest=setup(tmp_path,monkeypatch);monkeypatch.delenv("M15_ALLOW_MARKET_FABRIC_WRITE",raising=False)
    with pytest.raises(MarketFabricRegisterError,match="confirmation"):
        register_verified_m15_objects(db,manifest,readback_evidence=readback_for(manifest),confirm_write=False)
    with pytest.raises(MarketFabricRegisterError,match="must_be_YES"):
        register_verified_m15_objects(db,manifest,readback_evidence=readback_for(manifest),confirm_write=True)

def test_registers_only_after_verified_remote_manifest(tmp_path,monkeypatch):
    db,manifest=setup(tmp_path,monkeypatch);monkeypatch.setenv("M15_ALLOW_MARKET_FABRIC_WRITE","YES")
    out=register_verified_m15_objects(db,manifest,readback_evidence=readback_for(manifest),confirm_write=True,now=datetime(2026,12,13,tzinfo=timezone.utc))
    assert out["inserted_manifests"]==1 and out["inserted_partitions"]==1

def test_registration_is_idempotent(tmp_path,monkeypatch):
    db,manifest=setup(tmp_path,monkeypatch);monkeypatch.setenv("M15_ALLOW_MARKET_FABRIC_WRITE","YES")
    register_verified_m15_objects(db,manifest,readback_evidence=readback_for(manifest),confirm_write=True,now=datetime(2026,12,13,tzinfo=timezone.utc))
    out=register_verified_m15_objects(db,manifest,readback_evidence=readback_for(manifest),confirm_write=True,now=datetime(2026,12,14,tzinfo=timezone.utc))
    assert out["inserted_manifests"]==0 and out["inserted_partitions"]==0
    assert out["existing_manifests"]==1 and out["existing_partitions"]==1

def test_manifest_hash_mismatch_blocks_before_database_write(tmp_path,monkeypatch):
    db,manifest=setup(tmp_path,monkeypatch);monkeypatch.setenv("M15_ALLOW_MARKET_FABRIC_WRITE","YES")
    p=json.loads(manifest.read_text());p["objects"][0]["market_fabric_manifest_sha256"]="0"*64;manifest.write_text(json.dumps(p))
    with pytest.raises(MarketFabricRegisterError,match="sha256_mismatch"):
        register_verified_m15_objects(db,manifest,readback_evidence=readback_for(manifest),confirm_write=True)
