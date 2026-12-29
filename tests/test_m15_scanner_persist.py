import csv,hashlib,json,sqlite3
from datetime import datetime,timezone
import pytest
from m15_market_fabric_bootstrap import bootstrap_market_fabric
from m15_identity_import import import_verified_identities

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
    con=sqlite3.connect(db)
    con.execute("INSERT INTO data_manifests VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
      ("a"*64,"M15_OHLCV","1.0","tradingview-sdk",None,"MF0","15m","2026-12-01T09:00:00+00:00",
       "2026-12-01T09:15:00+00:00",1,123,"mega:DATA/SIMULAZIONARIO_EVIDENZE_CERTIFICATE/a.csv.gz","b"*64,
       "2026-12-01T09:15:00+00:00","2026-12-13T00:00:00+00:00","VERIFIED","run"))
    con.execute("INSERT INTO market_data_partitions VALUES(?,?,?,?,?,?,?,?,?)",
      ("p"*64,"MF0","15m","2026-12-01T09:00:00+00:00","2026-12-01T09:15:00+00:00","a"*64,1,"VERIFIED","2026-12-13T00:00:00Z"))
    con.commit();con.close()
    event={"event_id":"c"*64,"scanner_id":"TREND","listing_id":"MF0","timeframe":"15m",
      "bar_close_time_utc":"2026-12-01T09:15:00+00:00","event_code":"EMA_TREND_BULLISH_ALIGNMENT",
      "direction":"LONG","details":{"close":10.5},"data_manifest_sha256":"a"*64,"input_manifest_sha256s":["a"*64],
      "scanner_version":"m15-shadow-1.0.0","config_sha256":"d"*64,"lookahead_used":False,"calendar_sha256":"e"*64}
    replay={"status":"REPLAYED","lookahead_used":False,"future_outcomes_loaded":False,
      "reports":[{"lookahead_used":False,"future_outcomes_loaded":False,"events":[event]}],
      "calendar_completeness_verified":True,"calendar_sha256":"e"*64}
    return db,replay

def test_persistence_requires_explicit_gate(tmp_path,monkeypatch):
    db,replay=setup(tmp_path,monkeypatch);monkeypatch.delenv("M15_ALLOW_SCANNER_LEDGER_WRITE",raising=False)
    with pytest.raises(ScannerPersistenceError,match="confirmation"):
        persist_scanner_detections(db,replay,confirm_write=False)
    with pytest.raises(ScannerPersistenceError,match="must_be_YES"):
        persist_scanner_detections(db,replay,confirm_write=True)

def test_persists_only_first_detection_without_outcomes(tmp_path,monkeypatch):
    db,replay=setup(tmp_path,monkeypatch);monkeypatch.setenv("M15_ALLOW_SCANNER_LEDGER_WRITE","YES")
    out=persist_scanner_detections(db,replay,confirm_write=True,now=datetime(2026,12,13,tzinfo=timezone.utc))
    assert out["inserted_opportunities"]==1 and out["inserted_events"]==1
    con=sqlite3.connect(db)
    assert con.execute("SELECT detector_decision FROM scanner_opportunities").fetchone()[0]=="DETECTED"
    assert con.execute("SELECT COUNT(*) FROM reference_results").fetchone()[0]==0
    con.close()

def test_persistence_is_idempotent(tmp_path,monkeypatch):
    db,replay=setup(tmp_path,monkeypatch);monkeypatch.setenv("M15_ALLOW_SCANNER_LEDGER_WRITE","YES")
    persist_scanner_detections(db,replay,confirm_write=True,now=datetime(2026,12,13,tzinfo=timezone.utc))
    out=persist_scanner_detections(db,replay,confirm_write=True,now=datetime(2026,12,14,tzinfo=timezone.utc))
    assert out["inserted_events"]==0 and out["existing_events"]==1

def test_future_outcome_fields_are_rejected(tmp_path,monkeypatch):
    db,replay=setup(tmp_path,monkeypatch);monkeypatch.setenv("M15_ALLOW_SCANNER_LEDGER_WRITE","YES")
    replay["reports"][0]["events"][0]["outcome_status"]="SUCCESS"
    with pytest.raises(ScannerPersistenceError,match="future_outcome_fields"):
        persist_scanner_detections(db,replay,confirm_write=True)
