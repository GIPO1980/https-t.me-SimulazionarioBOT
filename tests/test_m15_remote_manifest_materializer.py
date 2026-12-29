import csv,hashlib,json,sqlite3
from datetime import datetime,timezone
import pytest
from m15_market_fabric_bootstrap import bootstrap_market_fabric
from m15_identity_import import import_verified_identities
from m15_remote_manifest_materializer import MaterializationError,materialize_verified_m15_partitions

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
    raw=b"csv bytes"
    content=hashlib.sha256(raw).hexdigest();mf="b"*64
    remote="mega:DATA/SIMULAZIONARIO_EVIDENZE_CERTIFICATE/objects/M15/MF0/x.csv.gz"
    con=sqlite3.connect(db)
    con.execute("INSERT INTO data_manifests VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
      (mf,"M15_OHLCV","1.0","tradingview-sdk",None,"MF0","15m","2026-12-01T09:00:00+00:00",
       "2026-12-01T09:15:00+00:00",1,len(raw),remote,content,"2026-12-01T09:15:00+00:00",
       "2026-12-13T00:00:00+00:00","VERIFIED","run"))
    con.execute("INSERT INTO market_data_partitions VALUES(?,?,?,?,?,?,?,?,?)",
      ("p"*64,"MF0","15m","2026-12-01T09:00:00+00:00","2026-12-01T09:15:00+00:00",mf,1,"VERIFIED","2026-12-13T00:00:00Z"))
    con.commit();con.close()
    return db,cat,report,raw

def test_materializer_requires_readback_authorization(tmp_path,monkeypatch):
    db,cat,report,raw=setup(tmp_path,monkeypatch);monkeypatch.delenv("M15_ALLOW_MEGA_READBACK",raising=False)
    with pytest.raises(MaterializationError,match="must_be_YES"):
        materialize_verified_m15_partitions(cat,report,db,tmp_path/"out",confirm_readback=True)

def test_materializes_only_sha_verified_existing_m15_partitions(tmp_path,monkeypatch):
    db,cat,report,raw=setup(tmp_path,monkeypatch);monkeypatch.setenv("M15_ALLOW_MEGA_READBACK","YES")
    def runner(args):
        Path(args[-1]).write_bytes(raw)
    out=materialize_verified_m15_partitions(cat,report,db,tmp_path/"out",confirm_readback=True,
      now=datetime(2026,12,13,tzinfo=timezone.utc),runner=runner)
    assert out["status"]=="PASS" and out["object_count"]==1 and out["mega_written"] is False
    manifest=json.loads(Path(out["manifest_path"]).read_text())
    assert manifest["objects"][0]["market_fabric_manifest_sha256"]=="b"*64

def test_sha_mismatch_blocks_scanner_manifest(tmp_path,monkeypatch):
    db,cat,report,raw=setup(tmp_path,monkeypatch);monkeypatch.setenv("M15_ALLOW_MEGA_READBACK","YES")
    def runner(args): Path(args[-1]).write_bytes(b"wrong")
    with pytest.raises(MaterializationError,match="SHA256_OR_SIZE_MISMATCH"):
        materialize_verified_m15_partitions(cat,report,db,tmp_path/"out",confirm_readback=True,
          now=datetime(2026,12,13,tzinfo=timezone.utc),runner=runner)
