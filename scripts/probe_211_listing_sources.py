#!/usr/bin/env python3
"""Read-only TradingView symbol-source probe for the canonical 211 listings.

Combines the immutable BASE169 CSV with the 42 GEM candidate manifest.
Queries TradingView symbol search only: it does NOT fetch M15 bars, write a
database, upload to MEGA, alter Git state, or certify official GEM membership.
"""
from __future__ import annotations

import argparse
import csv
import json
import os
import time
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from listing_resolver import (
    ListingRequest,
    resolve_listing,
    tradingview_search_adapter,
)

EXPECTED_BASE = 169
EXPECTED_GEM = 42
EXPECTED_TOTAL = 211
DEFAULT_BASE = Path.home() / "storage/shared/Documents/BASE_169_20261212.csv"
GEM_MANIFEST = Path(__file__).resolve().parents[1] / "data/gem_42_candidate_listings.csv"


def load_base(path: Path) -> list[dict[str, str]]:
    with path.open("r", encoding="utf-8-sig", newline="") as stream:
        source = list(csv.DictReader(stream))
    # The source matrix contains repeated timeframe rows. Keep one listing row
    # per instrument_id+ticker+market; do not collapse different venues.
    unique: dict[tuple[str, str, str], dict[str, str]] = {}
    for row in source:
        key = (
            (row.get("instrument_id") or "").strip(),
            (row.get("ticker") or "").strip(),
            (row.get("market") or "").strip(),
        )
        if not all(key):
            continue
        unique.setdefault(key, row)
    rows = list(unique.values())
    if len(rows) != EXPECTED_BASE:
        raise ValueError(
            f"base169_listing_count_mismatch:{len(rows)} expected:{EXPECTED_BASE}"
        )
    return rows


def load_gem(path: Path) -> list[dict[str, str]]:
    with path.open("r", encoding="utf-8-sig", newline="") as stream:
        rows = list(csv.DictReader(stream))
    if len(rows) != EXPECTED_GEM:
        raise ValueError(f"gem42_manifest_count_mismatch:{len(rows)} expected:{EXPECTED_GEM}")
    return rows


def asset_class(value: str) -> str:
    value = (value or "stock").strip().lower()
    aliases = {"shares": "stock", "equity": "stock", "azioni": "stock"}
    return aliases.get(value, value)


def compact_candidates(resolution: Any) -> list[dict[str, Any]]:
    return [
        {
            "symbol": c.symbol,
            "name": c.name,
            "exchange": c.exchange,
            "segment": c.segment,
            "isin": c.isin,
            "type": c.asset_type,
            "currency": c.currency,
            "isin_match": c.isin_match,
            "market_match": c.market_match,
            "segment_match": c.segment_match,
            "type_match": c.type_match,
        }
        for c in resolution.candidates
    ]


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--base", type=Path, default=DEFAULT_BASE)
    parser.add_argument("--delay", type=float, default=0.25)
    parser.add_argument("--output-dir", type=Path, default=Path("reports/source-probe-211"))
    args = parser.parse_args()

    if not args.base.is_file():
        raise SystemExit(f"BASE169_NOT_FOUND:{args.base}")
    if not GEM_MANIFEST.is_file():
        raise SystemExit(f"GEM42_MANIFEST_NOT_FOUND:{GEM_MANIFEST}")

    base_rows = load_base(args.base)
    gem_rows = load_gem(GEM_MANIFEST)
    requests: list[tuple[ListingRequest, str]] = []

    for row in base_rows:
        listing_id = "|".join((
            (row.get("instrument_id") or "").strip(),
            (row.get("ticker") or "").strip(),
            (row.get("market") or "").strip(),
        ))
        request = ListingRequest(
            listing_id=listing_id,
            name=(row.get("name") or row.get("ticker") or "").strip(),
            ticker=(row.get("ticker") or "").strip(),
            market=(row.get("market") or "").strip(),
            isin=(row.get("isin") or "").strip(),
            area=(row.get("universe") or "BASE169").strip(),
            currency=(row.get("currency") or "").strip(),
            asset_class=asset_class(row.get("asset_class") or "stock"),
        )
        requests.append((request, "BASE169"))

    for row in gem_rows:
        ticker = (row.get("gem_ticker_candidate") or "").strip()
        request = ListingRequest(
            listing_id=f"GEM42|{ticker}",
            name=(row.get("company_candidate") or "").strip(),
            ticker=ticker,
            market="GEM",
            isin=(row.get("isin_candidate") or "").strip(),
            area="GEM42",
            asset_class="stock",
            required_segment="GEM",
        )
        requests.append((request, "GEM42"))

    if len(requests) != EXPECTED_TOTAL:
        raise SystemExit(f"TOTAL_LISTING_COUNT_MISMATCH:{len(requests)}")

    try:
        from tradingview_sdk import TradingView
    except Exception as exc:
        raise SystemExit(f"TRADINGVIEW_SDK_IMPORT_ERROR:{type(exc).__name__}:{exc}")

    tv = TradingView()
    raw_search = tradingview_search_adapter(tv, country="", search_type=None, lang="en")

    def throttled_search(query: str):
        time.sleep(max(0.0, args.delay))
        return raw_search(query)

    output_rows: list[dict[str, Any]] = []
    counts: Counter[str] = Counter()

    for index, (request, area) in enumerate(requests, 1):
        try:
            result = resolve_listing(request, throttled_search)
            status = result.status
            reason = result.reason
            candidates = compact_candidates(result)

            # TradingView search cannot certify Borsa Italiana's GEM segment.
            # Keep every candidate row, but fail closed until official evidence
            # explicitly links the listing to the GEM segment.
            if area == "GEM42":
                status = "NOT_VERIFIED"
                reason = "official_borsa_italiana_gem_segment_evidence_required"
        except Exception as exc:
            status = "API_ERROR"
            reason = f"{type(exc).__name__}:{exc}"
            candidates = []

        if status == "RESOLVED":
            bucket = "RISOLTO"
        elif status == "AMBIGUOUS":
            bucket = "AMBIGUO"
        elif status == "API_ERROR":
            bucket = "ERRORE_API"
        else:
            bucket = "NON_VERIFICATO"

        counts[bucket] += 1
        output_rows.append({
            "index": index,
            "area": area,
            "listing_id": request.listing_id,
            "name": request.name,
            "ticker": request.ticker,
            "market": request.market,
            "isin": request.isin,
            "status": bucket,
            "resolver_status": status,
            "reason": reason,
            "selected_symbol": result.selected.symbol if "result" in locals() and result.selected else "",
            "selected_exchange": result.selected.exchange if "result" in locals() and result.selected else "",
            "selected_isin": result.selected.isin if "result" in locals() and result.selected else "",
            "candidate_count": len(candidates),
            "candidates_json": json.dumps(candidates, ensure_ascii=False, separators=(",", ":")),
        })
        # Avoid carrying a previous iteration's result into an exception row.
        if "result" in locals():
            del result
        print(f"[{index:03d}/{EXPECTED_TOTAL}] {bucket:15s} {area:6s} {request.ticker} | {reason}")

    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    output_dir = args.output_dir
    output_dir.mkdir(parents=True, exist_ok=True)
    csv_path = output_dir / f"tradingview-source-probe-211-{stamp}.csv"
    json_path = output_dir / f"tradingview-source-probe-211-{stamp}.json"

    fields = list(output_rows[0].keys())
    with csv_path.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=fields)
        writer.writeheader()
        writer.writerows(output_rows)

    summary = {
        "status": "SOURCE_PROBE_COMPLETED",
        "source": "TradingView SDK search_symbols",
        "base_csv": str(args.base.resolve()),
        "base_count": len(base_rows),
        "gem_manifest": str(GEM_MANIFEST),
        "gem_candidate_count": len(gem_rows),
        "total_listing_count": len(output_rows),
        "status_counts": dict(counts),
        "m15_bars_downloaded": False,
        "database_modified": False,
        "mega_upload_performed": False,
        "official_gem_membership_certified": False,
        "csv_report": str(csv_path.resolve()),
    }
    json_path.write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("\n=== RIEPILOGO SORGENTI 211 ===")
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    print(f"REPORT_JSON={json_path.resolve()}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
