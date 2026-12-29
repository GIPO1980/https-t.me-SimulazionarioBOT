import csv,hashlib,json
from datetime import datetime,timezone
import pytest
from m15_market_fabric_bootstrap import bootstrap_market_fabric
from m15_identity_import import IdentityImportError,import_verified_identities

def setup(tmp_path,monkeypatch):
    monkeypatch.setenv("M15_ALLOW_DB_CREATE","YES")
    db=tmp_path/"fabric.sqlite"
    bootstrap_market_fabric(db,confirm_create=True)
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
    return db,cat,report

def test_import_requires_explicit_gates(tmp_path,monkeypatch):
    db,cat,rep=setup(tmp_path,monkeypatch);monkeypatch.delenv("M15_ALLOW_IDENTITY_IMPORT",raising=False)
    with pytest.raises(IdentityImportError,match="confirmation"):
        import_verified_identities(cat,rep,db,confirm_import=False)
    with pytest.raises(IdentityImportError,match="must_be_YES"):
        import_verified_identities(cat,rep,db,confirm_import=True)

def test_imports_only_verified_identity_records(tmp_path,monkeypatch):
    db,cat,rep=setup(tmp_path,monkeypatch);monkeypatch.setenv("M15_ALLOW_IDENTITY_IMPORT","YES")
    out=import_verified_identities(cat,rep,db,confirm_import=True,now=datetime(2026,12,13,tzinfo=timezone.utc))
    assert out["inserted_instruments"]==1 and out["inserted_listings"]==1
    assert out["inserted_quarantine_candidates"]==211
    assert out["market_data_downloaded"] is False and out["mega_written"] is False

def test_import_is_idempotent_and_append_only(tmp_path,monkeypatch):
    db,cat,rep=setup(tmp_path,monkeypatch);monkeypatch.setenv("M15_ALLOW_IDENTITY_IMPORT","YES")
    now=datetime(2026,12,13,tzinfo=timezone.utc)
    first=import_verified_identities(cat,rep,db,confirm_import=True,now=now)
    second=import_verified_identities(cat,rep,db,confirm_import=True,now=datetime(2026,12,14,tzinfo=timezone.utc))
    assert first["inserted_listings"]==1
    assert second["inserted_listings"]==0 and second["already_present_listings"]==1

def test_conflicting_existing_listing_blocks_without_partial_insert(tmp_path,monkeypatch):
    import sqlite3
    db,cat,rep=setup(tmp_path,monkeypatch);monkeypatch.setenv("M15_ALLOW_IDENTITY_IMPORT","YES")
    import_verified_identities(cat,rep,db,confirm_import=True,now=datetime(2026,12,13,tzinfo=timezone.utc))
    con=sqlite3.connect(db);con.execute("INSERT INTO instruments(instrument_id,instrument_name,asset_class,source_name,quality_status,recorded_at) VALUES('I1','Other','EQUITY','x','VERIFIED','2026-12-13T00:00:00Z')");con.commit();con.close()
    payload=json.loads(rep.read_text());payload["records"][0]["market_fabric_instrument_id"]="I1"
    payload["records"][0]["market_fabric_listing_id"]="MF1"
    rep.write_text(json.dumps(payload))
    with pytest.raises(IdentityImportError,match="existing_instrument_conflict"):
        import_verified_identities(cat,rep,db,confirm_import=True)
    con=sqlite3.connect(db)
    assert con.execute("SELECT COUNT(*) FROM listings WHERE listing_id='MF1'").fetchone()[0]==0
    con.close()

def test_no_verified_identities_only_enter_quarantine(tmp_path,monkeypatch):
    db,cat,rep=setup(tmp_path,monkeypatch)
    payload=json.loads(rep.read_text())
    payload["records"][0]={"canonical_listing_id":"L0","status":"PENDING","ticker":"T0"}
    rep.write_text(json.dumps(payload))
    monkeypatch.setenv("M15_ALLOW_IDENTITY_IMPORT","YES")
    out=import_verified_identities(cat,rep,db,confirm_import=True)
    assert out["status"]=="QUARANTINE_ONLY"
    assert out["inserted_quarantine_candidates"]==212
    assert out["inserted_instruments"]==0 and out["inserted_listings"]==0
    import sqlite3
    con=sqlite3.connect(db)
    assert con.execute("SELECT COUNT(*) FROM identity_quarantine").fetchone()[0]==212
    assert con.execute("SELECT COUNT(*) FROM listings").fetchone()[0]==0
    con.close()
