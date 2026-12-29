from datetime import datetime, timezone
import csv, hashlib, json, sqlite3
import pytest
from m15_identity_coverage import IdentityCoverageError, inspect_identity_and_coverage

def fixture(tmp_path, unresolved=()):
    cat=tmp_path/"catalog.csv"
    with cat.open("w",newline="") as f:
        w=csv.DictWriter(f,fieldnames=["listing_id","ticker"]); w.writeheader()
        for i in range(214): w.writerow({"listing_id":f"L{i}","ticker":f"T{i}"})
    digest=hashlib.sha256(cat.read_bytes()).hexdigest(); records=[]
    for i in range(214):
        status="UNRESOLVED" if i in unresolved else "VERIFIED"
        r={"canonical_listing_id":f"L{i}","ticker":f"T{i}","status":status}
        if status=="VERIFIED": r.update({"identity_class":"EQUITY","isin":f"ISIN{i}","mic":"XMIL","currency":"EUR",
          "market_name":"Borsa","calendar_key":"XMIL","provider_name":"TV","provider_symbol":f"MIL:T{i}","tradingview_symbol":f"MIL:T{i}",
          "market_fabric_instrument_id":f"I{i}","market_fabric_listing_id":f"MF{i}","instrument_name":f"Title {i}","evidence":[{"source":"exchange","reference":f"ref{i}","source_url":f"https://exchange.example/ref{i}",
                              "source_sha256":"a"*64,"checked_at_utc":"2026-12-13T00:00:00Z"}]})
        records.append(r)
    report=tmp_path/"identity.json"; report.write_text(json.dumps({"schema_version":"1.0","catalog_sha256":digest,"records":records}))
    db=tmp_path/"fabric.sqlite"; c=sqlite3.connect(db)
    c.executescript("""CREATE TABLE instruments(instrument_id TEXT,asset_class TEXT,quality_status TEXT,instrument_name TEXT,isin TEXT);
    CREATE TABLE listings(listing_id TEXT,instrument_id TEXT,ticker TEXT,provider_name TEXT,provider_symbol TEXT,tradingview_symbol TEXT,quality_status TEXT,market_name TEXT,mic TEXT,currency TEXT,isin TEXT,instrument_kind TEXT);
    CREATE TABLE data_manifests(manifest_sha256 TEXT,listing_id TEXT,timeframe TEXT,interval_start_utc TEXT,interval_end_utc TEXT,verification_status TEXT,content_sha256 TEXT,object_path TEXT);
    CREATE TABLE market_data_partitions(listing_id TEXT,timeframe TEXT,interval_start_utc TEXT,interval_end_utc TEXT,manifest_sha256 TEXT,row_count INTEGER,quality_status TEXT);""")
    for i in range(214):
        if i not in unresolved:
            c.execute("INSERT INTO instruments VALUES(?,?,?,?,?)",(f"I{i}","EQUITY","VERIFIED",f"Title {i}",f"ISIN{i}"))
            c.execute("INSERT INTO listings VALUES(?,?,?,?,?,?,?,?,?,?,?,?)",(f"MF{i}",f"I{i}",f"T{i}","TV",f"MIL:T{i}",f"MIL:T{i}","VERIFIED","Borsa","XMIL","EUR",f"ISIN{i}","CASH"))
    c.commit(); c.close()
    return cat,report,db

def test_unresolved_classified_separately_and_no_bars(tmp_path):
    cat,rep,db=fixture(tmp_path,{4,7})
    out=inspect_identity_and_coverage(cat,rep,db,as_of_utc=datetime(2026,12,13,tzinfo=timezone.utc))
    assert out["verified_identity_count"]==212 and out["unresolved_identity_count"]==2
    assert out["coverage_status_counts_for_verified_identities"]=={"NO_REGISTERED_M15_PARTITION":212}
    assert out["raw_object_sha256_recomputed"] is False

def test_catalog_fingerprint_mismatch_blocks(tmp_path):
    cat,rep,db=fixture(tmp_path); p=json.loads(rep.read_text()); p["catalog_sha256"]="0"*64; rep.write_text(json.dumps(p))
    with pytest.raises(IdentityCoverageError,match="fingerprint"): inspect_identity_and_coverage(cat,rep,db)

def test_duplicate_market_fabric_mapping_blocks(tmp_path):
    cat,rep,db=fixture(tmp_path); p=json.loads(rep.read_text()); p["records"][1]["market_fabric_listing_id"]="MF0"; rep.write_text(json.dumps(p))
    with pytest.raises(IdentityCoverageError,match="duplicate_market_fabric"): inspect_identity_and_coverage(cat,rep,db)

def test_incomplete_evidence_blocks(tmp_path):
    cat,rep,db=fixture(tmp_path); p=json.loads(rep.read_text()); p["records"][0]["evidence"]=[]; rep.write_text(json.dumps(p))
    with pytest.raises(IdentityCoverageError,match="identity_report_invalid"): inspect_identity_and_coverage(cat,rep,db)

def test_verified_partition_metadata_is_counted_but_not_called_byte_verified(tmp_path):
    cat,rep,db=fixture(tmp_path)
    c=sqlite3.connect(db)
    digest="a"*64
    c.execute("INSERT INTO data_manifests VALUES(?,?,?,?,?,?,?,?)",(digest,"MF0","15m","2026-12-01T00:00:00+00:00","2026-12-02T00:00:00+00:00","VERIFIED","b"*64,"objects/m15/a.parquet"))
    c.execute("INSERT INTO market_data_partitions VALUES(?,?,?,?,?,?,?)",
      ("MF0","15m","2026-12-01T00:00:00+00:00","2026-12-02T00:00:00+00:00",digest,96,"VERIFIED"))
    c.commit(); c.close()
    out=inspect_identity_and_coverage(cat,rep,db,
      as_of_utc=datetime(2026,12,13,tzinfo=timezone.utc))
    assert out["coverage_status_counts_for_verified_identities"]["REGISTERED_VERIFIED_PARTITION_METADATA"]==1
    assert out["coverage"][0]["registered_rows_in_intersecting_partitions"]==96
    assert out["raw_object_sha256_recomputed"] is False
