#!/usr/bin/env python3
"""Validate the versioned 214-listing canonical catalog without rewriting it."""
from __future__ import annotations
import argparse
import csv
from collections import Counter
from pathlib import Path

EXPECTED_LOTS = {"BASE169": 169, "GEM42": 42, "ALIBABA_HK": 1, "INDEX2": 2}

def validate(path: Path) -> dict:
    with path.open(encoding="utf-8-sig", newline="") as stream:
        rows = list(csv.DictReader(stream))
    if len(rows) != 214:
        raise ValueError(f"CANONICAL_LISTING_COUNT:{len(rows)} expected 214")
    ids = [row.get("listing_id", "").strip() for row in rows]
    if any(not value for value in ids) or len(set(ids)) != 214:
        raise ValueError("CANONICAL_LISTING_ID_MISSING_OR_DUPLICATE")
    lots = Counter(row.get("perimeter_lot", "") for row in rows)
    if dict(lots) != EXPECTED_LOTS:
        raise ValueError(f"CANONICAL_LOT_COUNTS:{dict(lots)}")
    if {row.get("perimeter_id") for row in rows} != {"CANONICAL_214"}:
        raise ValueError("CANONICAL_PERIMETER_ID_MISMATCH")
    required = {"listing_id", "ticker", "market", "currency", "tradingview_symbol_candidate"}
    if not required.issubset(rows[0]):
        raise ValueError("CANONICAL_REQUIRED_COLUMNS_MISSING")
    return {"rows": len(rows), "lots": dict(lots), "rows_data": rows}

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--catalog", type=Path, default=Path("data/canonical_listing_universe_214.csv"))
    args = parser.parse_args()
    result = validate(args.catalog)
    print("CANONICAL_214=PASS rows=214 BASE169=169 GEM42=42 ALIBABA_HK=1 INDEX2=2")
    print(f"UNIQUE_LISTING_IDS={result['rows']}")
    print(f"CATALOG={args.catalog}")

if __name__ == "__main__":
    main()
