"""Conservative official-document links for Instrument Intelligence.

This module never scrapes or downloads documents. It exposes exact URLs only
when supplied as verified metadata, plus official SEC search routes for
instrument families whose disclosures commonly appear in EDGAR.
"""
from __future__ import annotations

from urllib.parse import quote
from urllib.parse import urlparse
from typing import Any

_SEC_FAMILIES = {"WARRANT", "ADR_GDR", "BOND", "SPAC_RIGHT", "STRUCTURED", "PREFERRED"}


def _safe_https_url(value: Any) -> str | None:
    if not isinstance(value, str) or not value.strip():
        return None
    url = value.strip()
    parsed = urlparse(url)
    if parsed.scheme != "https" or not parsed.hostname or parsed.username or parsed.password:
        return None
    host = parsed.hostname.lower().rstrip(".")
    if host in {"localhost"} or host.endswith(".localhost") or host.endswith(".local"):
        return None
    return url


def build_official_source_links(candidate: dict[str, Any], family: str) -> list[dict[str, str]]:
    """Return verified direct links and safe official search routes, never guessed issuer pages."""
    raw = candidate.get("raw_metadata") or {}
    if not isinstance(raw, dict):
        raw = {}
    links: list[dict[str, str]] = []
    seen: set[str] = set()

    # Direct URLs are admitted only from explicit, separately verified fields.
    direct_fields = (
        ("official_instrument_url", "Pagina ufficiale dello strumento"),
        ("official_holdings_url", "Composizione ufficiale / holdings"),
        ("official_factsheet_url", "Factsheet ufficiale"),
        ("official_prospectus_url", "Prospetto ufficiale"),
        ("official_contract_url", "Contratto ufficiale"),
        ("official_investor_relations_url", "Investor Relations ufficiale"),
    )
    for key, label in direct_fields:
        url = _safe_https_url(candidate.get(key) or raw.get(key))
        verified_key = key + "_verified"
        verified = candidate.get(verified_key, raw.get(verified_key, False)) is True
        if url and verified and url not in seen:
            links.append({"label": label, "url": url, "status": "DIRECT_URL_VERIFIED"})
            seen.add(url)

    if family in _SEC_FAMILIES:
        query = candidate.get("isin") or candidate.get("symbol") or candidate.get("display_name")
        if query:
            url = "https://www.sec.gov/edgar/search/#/q=" + quote(str(query), safe="")
            if url not in seen:
                links.append({
                    "label": "SEC EDGAR — ricerca documenti ufficiali",
                    "url": url,
                    "status": "OFFICIAL_SEARCH_ROUTE_NOT_A_MATCHED_FILING",
                })
                seen.add(url)

    if family == "ETF" and not any(x["status"] == "DIRECT_URL_VERIFIED" for x in links):
        links.append({
            "label": "Pagina holdings ufficiale non ancora individuata",
            "url": "",
            "status": "NOT_FOUND_NO_LINK_INVENTED",
        })
    if family == "WARRANT" and not any(x["status"] == "DIRECT_URL_VERIFIED" for x in links):
        links.append({
            "label": "Prospetto/contratto specifico non ancora individuato",
            "url": "",
            "status": "NOT_FOUND_NO_LINK_INVENTED",
        })
    return links
