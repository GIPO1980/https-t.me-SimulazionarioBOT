#!/usr/bin/env python3
"""CLI entry point for the fail-closed six-stage M15 pipeline."""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0,str(ROOT))

def main(argv=None):
    parser=argparse.ArgumentParser(description="Run the canonical 214-listing M15 pipeline.")
    parser.add_argument("--run-id",help="Stable run ID; default is derived from catalog and identity report fingerprints.")
    parser.add_argument("--journal",help="Append-only pipeline journal path.")
    parser.add_argument("--allow-market-acquisition",action="store_true",
        help="Pass the orchestrator acquisition gate. Provider downloads still require M15_ALLOW_PROVIDER_DOWNLOAD=YES.")
    args=parser.parse_args(argv)
    catalog=ROOT/"data"/"canonical_listing_universe_214.csv"
    if catalog.is_symlink() or not catalog.is_file():
        raise SystemExit("STOP: canonical 214 catalog missing or unsafe")
    catalog_sha=hashlib.sha256(catalog.read_bytes()).hexdigest()
    identity_value=os.environ.get("M15_IDENTITY_REPORT")
    identity_sha="no-identity-report"
    if identity_value:
        identity_path=Path(identity_value).expanduser()
        if identity_path.is_symlink() or not identity_path.is_file():
            raise SystemExit("STOP: M15_IDENTITY_REPORT missing or unsafe")
        identity_sha=hashlib.sha256(identity_path.read_bytes()).hexdigest()[:12]
    run_id=args.run_id or "m15-"+catalog_sha[:12]+"-"+identity_sha
    journal_value=args.journal or os.environ.get("M15_PIPELINE_JOURNAL")
    journal=Path(journal_value).expanduser() if journal_value else (
        ROOT/"var"/"m15"/"runs"/run_id/"pipeline.jsonl")
    from m15_pipeline import build_default_pipeline
    pipeline=build_default_pipeline(
        journal_path=journal,run_id=run_id,catalog_fingerprint=catalog_sha,
        allow_market_acquisition=args.allow_market_acquisition)
    result=pipeline.run()
    output={"run_id":run_id,"catalog_sha256":catalog_sha,"journal_path":str(journal),
            "allow_market_acquisition":args.allow_market_acquisition,"result":result}
    print(json.dumps(output,ensure_ascii=False,sort_keys=True,indent=2))
    return 0 if result.get("status")=="PASS" else 2

if __name__=="__main__":
    try:
        raise SystemExit(main())
    except Exception as exc:
        print("STOP: "+type(exc).__name__+": "+str(exc),file=sys.stderr)
        raise SystemExit(2)
