#!/usr/bin/env python3
"""Prepare the local identity/database gates; never downloads or touches MEGA."""
from __future__ import annotations
import json, os, sys
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))

def main():
    database=os.environ.get("M15_DATABASE")
    report_out=os.environ.get("M15_IDENTITY_REPORT")
    certifications=os.environ.get("M15_IDENTITY_CERTIFICATIONS")
    if not database or not report_out:
        raise SystemExit("STOP: set M15_DATABASE and M15_IDENTITY_REPORT to explicit local paths")
    from m15_market_fabric_bootstrap import bootstrap_market_fabric
    from m15_identity_report import build_identity_report,write_identity_report
    db=bootstrap_market_fabric(database,confirm_create=os.environ.get("M15_ALLOW_DB_CREATE")=="YES")
    if db["status"] not in {"EXISTING_VALID","CREATED_AND_VERIFIED"}:
        raise RuntimeError("existing Market Fabric database is invalid; no repair attempted")
    cert_path=Path(certifications).expanduser() if certifications else None
    if cert_path is not None and not cert_path.is_file():
        raise SystemExit("STOP: M15_IDENTITY_CERTIFICATIONS file not found")
    report=build_identity_report(
        ROOT/"data"/"canonical_listing_universe_212.csv",
        cert_path,
    )
    written=write_identity_report(report,report_out)
    print(json.dumps({
        "database":db,"identity_report":written,
        "catalog_rows":report["record_count"],
        "identity_status_counts":report["identity_status_counts"],
        "verified_identity_count":report["verified_identity_count"],
        "unresolved_identity_count":report["unresolved_identity_count"],
        "pending_identity_count":report["pending_identity_count"],
        "non_verified_identity_count":report["non_verified_identity_count"],
        "market_data_downloaded":False,"mega_accessed":False,"market_fabric_data_written":False,
    },ensure_ascii=False,indent=2))
    imported=None
    if os.environ.get("M15_ALLOW_IDENTITY_IMPORT")=="YES":
        from m15_identity_import import import_verified_identities
        imported=import_verified_identities(
            ROOT/"data"/"canonical_listing_universe_212.csv",
            report_out,database,confirm_import=True)
        print(json.dumps({"identity_import":imported},ensure_ascii=False,indent=2))
    if report["verified_identity_count"]==0:
        print("STOP: nessuna identità certificata; candidati non verificati messi in quarantena solo se autorizzato; nessun download M15 consentito.")
        return 2
    if imported is None:
        print("STOP: identità certificate presenti ma import Market Fabric non autorizzato.")
        return 2
    return 0

if __name__=="__main__":
    try: raise SystemExit(main())
    except Exception as exc:
        print("STOP: "+type(exc).__name__+": "+str(exc),file=sys.stderr)
        raise SystemExit(2)
