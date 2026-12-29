"""On-demand Yahoo Finance discovery and Excel export.

Discovery is deliberately separate from OHLCV acquisition: this module makes one
Yahoo Search request and never downloads M15 bars or sends notifications.
"""
from __future__ import annotations

from datetime import datetime, timezone
from hashlib import sha256
from io import BytesIO
import json
import re
from typing import Any

import yfinance as yf
from openpyxl import Workbook

from .presentation import build_instrument_presentation


PROVIDER_RESULT_LIMIT = 100
SHEET_BY_CATEGORY = {
    "EQUITY": "EQUITIES",
    "ADR_GDR": "ADR_GDR",
    "OTC": "OTC",
    "ETF_ETC_FUND": "ETF_ETC_FUND",
    "INDEX": "INDICES",
    "COMMODITY": "COMMODITIES",
    "FUTURE": "FUTURES",
    "CURRENCY": "CURRENCIES",
    "CRYPTO": "CRYPTO",
    "OTHER": "OTHER",
}
COLUMNS = [
    "instrument_id", "listing_id", "entity_id", "symbol", "display_name", "quote_type", "discovery_source",
    "category", "secondary_categories_json", "subtype", "exchange", "exchange_display", "currency",
    "country", "description", "provider_score", "metadata_status",
    "classification_reason", "query", "retrieved_at_utc",
    "raw_metadata_json",
]


def _clean(value: Any) -> str | None:
    if value is None:
        return None
    value = str(value).strip()
    return value or None


def _norm(value: str | None) -> str:
    return re.sub(r"[^a-z0-9]+", " ", (value or "").casefold()).strip()


def _id(*parts: str | None) -> str:
    return sha256("|".join((p or "").strip() for p in parts).encode()).hexdigest()


_CATEGORY_ALIASES = {
    "ADR": ("adr", "adrs", "american depositary receipt", "depositary receipt"),
    "GDR": ("gdr", "gdrs", "global depositary receipt"),
    "ETF": ("etf", "etfs", "exchange traded fund", "exchange-traded fund"),
    "ETC": ("etc", "etcs", "exchange traded commodity"),
    "OTC": ("otc", "pink sheets", "otcq", "otc markets"),
    "INDEX": ("index", "indices", "indici", "indice"),
    "FUTURE": ("future", "futures", "contratto future", "contratti futures"),
    "CRYPTO": ("crypto", "cryptocurrency", "criptovaluta", "criptovalute"),
    "CURRENCY": ("currency", "currencies", "valuta", "valute", "forex", "fx"),
    "COMMODITY": ("commodity", "commodities", "materia prima", "materie prime"),
    "FUND": ("fund", "funds", "fondo", "fondi", "mutual fund"),
}

def _query_intent(query: str) -> tuple[str, list[str]]:
    remaining = query.casefold()
    requested = []
    for category, aliases in _CATEGORY_ALIASES.items():
        for alias in sorted(aliases, key=len, reverse=True):
            if re.search(r"(?<![a-z0-9])" + re.escape(alias) + r"(?![a-z0-9])", remaining):
                requested.append(category)
                remaining = re.sub(r"(?<![a-z0-9])" + re.escape(alias) + r"(?![a-z0-9])", " ", remaining)
    return re.sub(r"\s+", " ", remaining).strip(), list(dict.fromkeys(requested))

def _token_similarity(left: str, right: str) -> float:
    from difflib import SequenceMatcher
    a, b = _norm(left), _norm(right)
    if not a or not b:
        return 0.0
    return SequenceMatcher(None, a, b).ratio()

def _annotate_semantic_match(query: str, candidates: list[dict[str, Any]], requested: list[str]) -> list[dict[str, Any]]:
    query_tokens = [x for x in _norm(query).split() if len(x) >= 3]
    for candidate in candidates:
        names = [candidate.get("display_name") or "", candidate.get("description") or "", candidate.get("symbol") or ""]
        best = (0.0, None)
        for token in query_tokens:
            for name in names:
                for word in _norm(name).split():
                    score = _token_similarity(token, word)
                    if score > best[0]:
                        best = (score, word)
        category = candidate.get("category")
        candidate["requested_categories"] = requested
        candidate["category_match"] = (not requested or any(
            (wanted in ("ADR", "GDR") and (category == "ADR_GDR" or "ADR_GDR" in candidate.get("secondary_categories", []))) or
            (wanted == "ETF" and category == "ETF_ETC_FUND" and candidate.get("subtype") == "ETF") or
            (wanted == "ETC" and category == "ETF_ETC_FUND" and candidate.get("subtype") == "ETC") or
            (wanted == "FUND" and category == "ETF_ETC_FUND") or
            (wanted == "OTC" and category == "OTC") or
            (wanted == "INDEX" and category == "INDEX") or
            (wanted == "FUTURE" and category == "FUTURE") or
            (wanted == "CRYPTO" and category == "CRYPTO") or
            (wanted == "CURRENCY" and category == "CURRENCY") or
            (wanted == "COMMODITY" and category == "COMMODITY")
            for wanted in requested))
        if best[0] >= 0.78 and best[1] and _norm(best[1]) != _norm(query):
            candidate["query_correction"] = {
                "original": query, "suggested": (candidate.get("raw_metadata") or {}).get("shortname") or candidate.get("display_name"),
                "matched_name_token": best[1], "similarity": round(best[0], 3),
                "status": "SUGGESTED_PROVIDER_MATCH_NOT_AUTOCORRECTED"}
        else:
            candidate["query_correction"] = None
    return candidates

def classify_quote(quote: dict[str, Any]) -> tuple[str, str, str]:
    """Conservative classification; preserve Yahoo's original fields separately."""
    qt = (_clean(quote.get("quoteType")) or "").upper()
    exchange = " ".join(filter(None, [
        _clean(quote.get("exchange")), _clean(quote.get("exchDisp")),
        _clean(quote.get("market")),
    ])).upper()
    descriptors = " ".join(filter(None, [
        _clean(quote.get("typeDisp")), _clean(quote.get("longname")),
        _clean(quote.get("shortname")), _clean(quote.get("name")),
        _clean(quote.get("quoteSourceName")),
    ])).casefold()
    symbol = (_clean(quote.get("symbol")) or "").upper()

    is_depositary = any(x in descriptors for x in ("american depositary", "global depositary", "depositary receipt", "depositary share")) or bool(re.search(r"\b(adr|gdr)\b", descriptors))
    is_otc = any(x in exchange for x in ("OTC", "PINK", "PNK", "OTCQX", "OTCQB", "OQX", "OQB", "GREY"))
    if is_otc:
        return "OTC", "OTC depositary receipt" if is_depositary else "OTC security", "Provider venue identifies an OTC market"
    if is_depositary:
        return "ADR_GDR", "ADR/GDR (provider description)", "Provider description explicitly identifies a depositary instrument"
    if qt in {"ETF", "MUTUALFUND"}:
        subtype = "ETC" if "etc" in descriptors else ("ETF" if qt == "ETF" else "Mutual fund")
        return "ETF_ETC_FUND", subtype, "Yahoo quoteType"
    if qt in {"INDEX"}:
        return "INDEX", "Index", "Yahoo quoteType"
    if qt in {"FUTURE"}:
        subtype = "Continuous future" if symbol.endswith("=F") or "continuous" in descriptors else "Futures contract"
        return "FUTURE", subtype, "Yahoo quoteType"
    if qt in {"CURRENCY"}:
        return "CURRENCY", "Currency pair", "Yahoo quoteType"
    if qt in {"CRYPTOCURRENCY", "CRYPTO"}:
        return "CRYPTO", "Cryptocurrency", "Yahoo quoteType"
    if qt in {"COMMODITY"} or "commodity" in descriptors:
        return "COMMODITY", "Commodity representation", "Yahoo quoteType or provider description"
    if qt in {"EQUITY"}:
        return "EQUITY", "Equity (ordinary/other share; ADR status not established)", "Yahoo quoteType; subtype deliberately unconfirmed"
    return "OTHER", qt or "Unclassified", "Insufficient provider metadata for a safer category"


def _rank(query: str, quote: dict[str, Any]) -> float:
    q = _norm(query)
    symbol = _norm(_clean(quote.get("symbol")))
    names = [_norm(_clean(quote.get(k))) for k in ("shortname", "longname", "name")]
    if q and q == symbol:
        return 1000.0
    if q and q in names:
        return 900.0
    if q and any(q in n or n in q for n in names if n):
        return 700.0
    try:
        provider_score = float(quote.get("score") or 0)
    except (TypeError, ValueError):
        provider_score = 0.0
    return provider_score


def normalize_candidate(query: str, quote: dict[str, Any], retrieved_at: str, discovery_source: str = "Yahoo Search") -> dict[str, Any] | None:
    symbol = _clean(quote.get("symbol"))
    if not symbol:
        return None
    name = _clean(quote.get("longname")) or _clean(quote.get("shortname")) or _clean(quote.get("name")) or symbol
    exchange = _clean(quote.get("exchange"))
    exchange_display = _clean(quote.get("exchDisp"))
    quote_type = _clean(quote.get("quoteType"))
    category, subtype, reason = classify_quote(quote)
    descriptors = " ".join(str(quote.get(k) or "") for k in ("typeDisp", "longname", "shortname", "name")).casefold()
    is_depositary = any(x in descriptors for x in ("american depositary", "global depositary", "depositary receipt", "depositary share")) or bool(re.search(r"\b(adr|gdr)\b", descriptors))
    secondary_categories = ["ADR_GDR"] if category == "OTC" and is_depositary else []
    entity_id = _id(_norm(name))
    listing_id = _id(symbol, exchange)
    instrument_id = _id(symbol, exchange, quote_type)
    required_missing = [k for k, v in (("quoteType", quote_type), ("exchange", exchange), ("currency", _clean(quote.get("currency")))) if not v]
    metadata_status = "INCOMPLETE" if required_missing else "PROVIDER_METADATA_AVAILABLE"
    raw = json.dumps(quote, ensure_ascii=False, sort_keys=True, default=str)
    return {
        "instrument_id": instrument_id,
        "listing_id": listing_id,
        "entity_id": entity_id,
        "symbol": symbol,
        "display_name": name,
        "quote_type": quote_type,
        "discovery_source": discovery_source,
        "category": category,
        "secondary_categories": secondary_categories,
        "subtype": subtype,
        "exchange": exchange,
        "exchange_display": exchange_display,
        "currency": _clean(quote.get("currency")),
        "country": _clean(quote.get("country")),
        "description": _clean(quote.get("longname")) or _clean(quote.get("shortname")),
        "provider_score": _rank(query, quote),
        "metadata_status": metadata_status,
        "missing_metadata_fields": required_missing,
        "classification_reason": reason,
        "query": query,
        "retrieved_at_utc": retrieved_at,
        "raw_metadata": quote,
        "raw_metadata_json": raw,
        "relationship_group_id": entity_id,
        "relationship_status": "NAME_GROUP_ONLY_NOT_ISSUER_VERIFIED",
        "m15_availability": "NOT_CHECKED_UNTIL_EXPLICIT_SELECTION",
        "scan_eligibility": "NOT_CHECKED",
    }


class YahooDiscovery:
    def __init__(self, search_factory=None, lookup_factory=None, max_results: int = PROVIDER_RESULT_LIMIT):
        self.search_factory = search_factory or yf.Search
        self.lookup_factory = lookup_factory or yf.Lookup
        self.max_results = max(1, min(int(max_results), PROVIDER_RESULT_LIMIT))

    @staticmethod
    def _lookup_method(query: str) -> str | None:
        q = query.casefold()
        patterns = [
            (r"\b(etf|etfs|etc|etcs)\b", "get_etf"),
            (r"\b(mutual funds?|fondi)\b", "get_mutualfund"),
            (r"\b(indices|index|indici|indice)\b", "get_index"),
            (r"\b(futures?|contratti futures?)\b", "get_future"),
            (r"\b(currencies|currency|valute|cambi)\b", "get_currency"),
            (r"\b(crypto|cryptocurrency|cryptocurrencies|criptovalute)\b", "get_cryptocurrency"),
        ]
        for pattern, method in patterns:
            if re.search(pattern, q):
                return method
        return None

    def search(self, query: str) -> dict[str, Any]:
        query = (query or "").strip()
        if not query or len(query) > 160:
            raise ValueError("query_required_max_160_chars")
        retrieved_at = datetime.now(timezone.utc).isoformat()
        search_text, requested_categories = _query_intent(query)
        provider_query = search_text or query
        try:
            try:
                search_obj = self.search_factory(
                    provider_query, max_results=self.max_results, news_count=0, lists_count=0,
                    include_cb=False, include_nav_links=False, include_research=False,
                    include_cultural_assets=False, enable_fuzzy_query=True,
                    timeout=12, raise_errors=True,
                )
            except TypeError:
                # Compatibility with older yfinance Search signatures.
                search_obj = self.search_factory(provider_query, max_results=self.max_results)
            search_quotes = getattr(search_obj, "quotes", None) or []
            if not isinstance(search_quotes, list):
                raise ValueError("yahoo_search_quotes_schema_invalid")
            lookup_method = self._lookup_method(query)
            lookup_quotes = []
            lookup_error = None
            if lookup_method:
                try:
                    lookup_obj = self.lookup_factory(query)
                    lookup_quotes = getattr(lookup_obj, lookup_method)(count=self.max_results) or []
                    if not isinstance(lookup_quotes, list):
                        lookup_quotes = []
                except Exception as exc:
                    lookup_error = type(exc).__name__ + ":" + str(exc)

            # Merge only exact Yahoo instrument identities; never merge by company name.
            merged = {}
            sources = {}
            for source, batch in (("Yahoo Search", search_quotes), (f"Yahoo Lookup {lookup_method}" if lookup_method else "", lookup_quotes)):
                for quote in batch:
                    if not isinstance(quote, dict) or not _clean(quote.get("symbol")):
                        continue
                    identity = (_clean(quote.get("symbol")), _clean(quote.get("exchange")), _clean(quote.get("quoteType")))
                    if identity not in merged:
                        merged[identity] = dict(quote)
                        sources[identity] = {source} if source else set()
                    else:
                        for key, value in quote.items():
                            if merged[identity].get(key) in (None, "") and value not in (None, ""):
                                merged[identity][key] = value
                        if source:
                            sources[identity].add(source)

            candidates = []
            seen = set()
            for identity, quote in merged.items():
                source_label = "+".join(sorted(sources[identity]))
                candidate = normalize_candidate(provider_query, quote, retrieved_at, source_label)
                if candidate is None or candidate["instrument_id"] in seen:
                    continue
                seen.add(candidate["instrument_id"])
                candidates.append(candidate)
            candidates = _annotate_semantic_match(search_text or query, candidates, requested_categories)
            candidates.sort(key=lambda c: (bool(c.get("category_match")), c["provider_score"], c["symbol"]), reverse=True)
            provider_may_be_truncated = len(search_quotes) >= self.max_results or len(lookup_quotes) >= self.max_results
            public = []
            for candidate in candidates:
                item = {k: v for k, v in candidate.items() if k not in ("raw_metadata", "raw_metadata_json")}
                item["presentation"] = build_instrument_presentation(candidate)
                public.append(item)
            return {
                "query": query,
                "provider_query": provider_query,
                "requested_categories": requested_categories,
                "semantic_discovery": True,
                "provider": "Yahoo Finance via yfinance.Search" + (" + Lookup" if lookup_method else ""),
                "retrieved_at_utc": retrieved_at,
                "results": public,
                "result_count": len(public),
                "requested_provider_limit": self.max_results,
                "lookup_method": lookup_method,
                "lookup_result_count": len(lookup_quotes),
                "lookup_error": lookup_error,
                "may_be_truncated": provider_may_be_truncated,
                "selection_required": len(public) > 1,
                "m15_checked": False,
                "m15_downloaded": False,
                "telegram_sent": False,
                "coverage_notice": "Results are limited to instruments returned by Yahoo for this query; no global completeness is implied.",
                "_candidates_for_export": candidates,
            }
        except Exception as exc:
            return {
                "query": query, "provider": "Yahoo Finance via yfinance.Search",
                "retrieved_at_utc": retrieved_at, "results": [], "result_count": 0,
                "requested_provider_limit": self.max_results, "may_be_truncated": False,
                "selection_required": False, "m5_checked": False, "m5_downloaded": False,
                "telegram_sent": False, "provider_error": type(exc).__name__ + ":" + str(exc),
            }


def workbook_bytes(search_result: dict[str, Any]) -> BytesIO:
    """Create a self-contained query workbook; no disk writes or SQLite side effects."""
    wb = Workbook()
    manifest = wb.active
    manifest.title = "MANIFEST"
    manifest.append(["key", "value"])
    for key in ("query", "provider", "retrieved_at_utc", "result_count",
                "requested_provider_limit", "may_be_truncated", "coverage_notice"):
        manifest.append([key, json.dumps(search_result.get(key), ensure_ascii=False)])

    sheets = {}
    for sheet_name in list(dict.fromkeys(SHEET_BY_CATEGORY.values())) + ["ALIASES_RELATIONS", "PROVIDER_AUDIT"]:
        ws = wb.create_sheet(sheet_name)
        ws.append(COLUMNS if sheet_name not in ("ALIASES_RELATIONS", "PROVIDER_AUDIT") else
                  ["instrument_id", "listing_id", "entity_id", "symbol", "display_name", "category", "secondary_categories_json", "discovery_source",
                   "exchange", "currency", "query", "retrieved_at_utc", "relationship_status",
                   "raw_metadata_json"])
        sheets[sheet_name] = ws

    candidates = search_result.get("_candidates_for_export", [])
    for c in candidates:
        row = [json.dumps(c.get("secondary_categories", []), ensure_ascii=False) if k == "secondary_categories_json" else c.get(k) for k in COLUMNS]
        target_sheets = [SHEET_BY_CATEGORY.get(c["category"], "OTHER")]
        target_sheets.extend(SHEET_BY_CATEGORY[x] for x in c.get("secondary_categories", []) if x in SHEET_BY_CATEGORY)
        for target_sheet in set(target_sheets):
            sheets[target_sheet].append(row)
        relation = [c["instrument_id"], c["listing_id"], c["entity_id"], c["symbol"], c["display_name"],
                    c["category"], json.dumps(c.get("secondary_categories", [])), c["discovery_source"], c["exchange"], c["currency"], c["query"],
                    c["retrieved_at_utc"], c["relationship_status"], c["raw_metadata_json"]]
        sheets["ALIASES_RELATIONS"].append(relation)
        sheets["PROVIDER_AUDIT"].append(relation)

    output = BytesIO()
    wb.save(output)
    output.seek(0)
    return output
