import csv, hashlib, json
from datetime import datetime,timezone
import pytest
from m15_identity_report import IdentityReportError,build_identity_report,write_identity_report

def fixture(tmp_path):
    path=tmp_path/"catalog.csv"
    fields=["listing_id","ticker","isin","mic","currency","market","identity_status","source_mapping_status",
      "tradingview_symbol_candidate","source_instrument_id","source_evidence_status"]
    with path.open("w",newline="") as f:
        w=csv.DictWriter(f,fieldnames=fields);w.writeheader()
        for i in range(214):
            w.writerow({"listing_id":f"L{i}","ticker":f"T{i}","isin":f"ISIN{i}","mic":"XMIL","currency":"EUR",
              "market":"Milan","identity_status":"PENDING_IDENTITY_VERIFICATION",
              "source_mapping_status":"CANDIDATE_NOT_VERIFIED","tradingview_symbol_candidate":f"MIL:T{i}",
              "source_instrument_id":f"I{i}","source_evidence_status":"UNVERIFIED"})
    return path

def certificate(lid="L0"):
    return {"canonical_listing_id":lid,"status":"VERIFIED","identity_class":"EQUITY","ticker":"T0",
      "isin":"ISIN0","mic":"XMIL","currency":"EUR","market_name":"Milan","calendar_key":"XMIL",
      "provider_name":"TradingView","provider_symbol":"MIL:T0","tradingview_symbol":"MIL:T0",
      "market_fabric_instrument_id":"I0","market_fabric_listing_id":"MF0","instrument_name":"Title 0","instrument_kind":"CASH",
      "evidence":[{"source":"official-exchange","reference":"record-0","source_url":"https://exchange.example/record-0",
        "source_sha256":"a"*64,"checked_at_utc":"2026-12-13T00:00:00Z"}]}

def test_without_certification_never_promotes_candidate(tmp_path):
    cat=fixture(tmp_path)
    report=build_identity_report(cat,generated_at_utc=datetime(2026,12,13,tzinfo=timezone.utc))
    assert report["verified_identity_count"]==0
    assert report["identity_status_counts"]=={"PENDING":214}

def test_explicit_certification_promotes_only_matching_record(tmp_path):
    cat=fixture(tmp_path); digest=hashlib.sha256(cat.read_bytes()).hexdigest()
    cert=tmp_path/"cert.json";cert.write_text(json.dumps({"schema_version":"1.0","catalog_sha256":digest,"records":[certificate()]}))
    report=build_identity_report(cat,cert)
    assert report["verified_identity_count"]==1
    assert report["identity_status_counts"]["PENDING"]==213

def test_ticker_mismatch_cannot_be_certified(tmp_path):
    cat=fixture(tmp_path);digest=hashlib.sha256(cat.read_bytes()).hexdigest()
    row=certificate();row["ticker"]="WRONG"
    cert=tmp_path/"cert.json";cert.write_text(json.dumps({"schema_version":"1.0","catalog_sha256":digest,"records":[row]}))
    with pytest.raises(IdentityReportError,match="ticker_differs"): build_identity_report(cat,cert)

def test_report_write_is_exclusive_and_append_only(tmp_path):
    cat=fixture(tmp_path);report=build_identity_report(cat)
    path=tmp_path/"report.json"
    first=write_identity_report(report,path)
    with pytest.raises(IdentityReportError,match="exists"): write_identity_report(report,path)
    assert first["append_only"] is True
