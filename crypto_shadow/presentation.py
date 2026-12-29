"""Lightweight, renderer-ready Instrument Intelligence presentation contracts.

No provider calls, OHLCV downloads, image rendering or persistence occur here.
"""
from __future__ import annotations
from typing import Any

from .source_links import build_official_source_links

SCHEMA_VERSION = "1.0"
_FAMILY_SECTIONS = {
    "ETF": [
        ("composition", "Composizione", ["holdings", "weights", "top_10_weight", "holdings_count"]),
        ("exposure", "Esposizione", ["sectors", "countries", "currencies"]),
        ("structure", "Struttura del fondo", ["benchmark", "replication", "distribution_policy", "ter", "aum"]),
        ("risks", "Rischi e liquidità", ["tracking_difference", "spread", "securities_lending", "counterparty"]),
    ],
    "WARRANT": [
        ("contract", "Condizioni contrattuali", ["underlying", "strike", "expiry", "exercise_ratio", "exercise_style"]),
        ("status", "Stato e negoziabilità", ["listing_status", "exercise_status", "redemption_status"]),
        ("economics", "Valore economico", ["warrant_price", "underlying_price", "intrinsic_value", "time_value", "distance_to_strike"]),
        ("dilution", "Diluzione potenziale", ["shares_per_warrant", "potential_new_shares"]),
    ],
    "ADR_GDR": [
        ("depositary", "Rapporto depositario", ["underlying_security", "underlying_isin", "depositary_bank", "depositary_ratio"]),
        ("market", "Mercato e valuta", ["trading_venue", "trading_currency", "underlying_currency", "fx_exposure"]),
        ("fees", "Costi e distribuzioni", ["depositary_fee", "gross_dividend", "net_dividend", "withholding_tax"]),
    ],
    "BOND": [
        ("terms", "Condizioni del titolo", ["coupon_rate", "coupon_frequency", "maturity", "redemption_value"]),
        ("yield", "Rendimento e prezzo", ["clean_price", "dirty_price", "yield_to_maturity", "duration"]),
        ("credit", "Rischio emittente", ["issuer", "rating", "seniority", "collateral", "callable", "puttable"]),
    ],
    "FUTURE": [
        ("contract", "Specifiche del contratto", ["underlying", "contract_size", "tick_size", "multiplier", "settlement_type"]),
        ("calendar", "Calendario", ["expiry", "last_trade_date", "first_notice_date", "delivery_window"]),
        ("market", "Margini e curva", ["initial_margin", "maintenance_margin", "basis", "roll_yield", "curve_structure"]),
    ],
    "OPTION": [
        ("contract", "Condizioni dell'opzione", ["underlying", "call_put", "strike", "expiry", "exercise_style", "multiplier"]),
        ("valuation", "Valutazione", ["premium", "intrinsic_value", "time_value", "implied_volatility"]),
        ("greeks", "Sensibilità", ["delta", "gamma", "theta", "vega", "rho"]),
    ],
    "PREFERRED": [
        ("terms", "Condizioni", ["dividend_rate", "dividend_type", "cumulative", "call_date", "redemption_price"]),
        ("rights", "Diritti", ["seniority", "conversion_terms", "reset_terms", "voting_rights"]),
    ],
    "STRUCTURED": [
        ("terms", "Struttura e payoff", ["issuer", "underlying", "leverage", "inverse_exposure", "barriers", "autocall_terms", "maturity"]),
        ("credit", "Garanzie e controparte", ["collateral", "counterparty", "credit_risk", "redemption_terms"]),
    ],
    "SPAC_RIGHT": [
        ("transaction", "Operazione societaria", ["trust_value", "business_combination_deadline", "redemption_value", "merger_terms"]),
        ("rights", "Diritti e diluizione", ["right_conversion_ratio", "warrant_ratio", "expiry", "dilution"]),
    ],
}
_COMMON = [
    ("identity", "Identità e classificazione", ["issuer", "instrument_type", "symbol", "isin", "exchange", "country", "currency"]),
    ("events", "Eventi e scadenze", ["next_event", "event_date", "corporate_actions"]),
    ("provenance", "Fonti e affidabilità", ["source", "source_url", "retrieved_at_utc", "verification_status"]),
]

def _family(candidate: dict[str, Any]) -> str:
    category = str(candidate.get("category") or "").upper()
    subtype = str(candidate.get("subtype") or "").upper()
    quote_type = str(candidate.get("quote_type") or "").upper()
    description = str(candidate.get("description") or "").upper()
    combined = " ".join((category, subtype, quote_type, description))
    if "WARRANT" in combined: return "WARRANT"
    if "OPTION" in combined: return "OPTION"
    if "BOND" in combined or "DEBT" in combined: return "BOND"
    if "PREFERRED" in combined: return "PREFERRED"
    if "ADR" in combined or "GDR" in combined or category == "ADR_GDR": return "ADR_GDR"
    if "ETF" in combined or category == "ETF_ETC_FUND": return "ETF"
    if "FUTURE" in combined or category == "FUTURE": return "FUTURE"
    if any(token in combined for token in ("ETN", "ETC", "STRUCTURED", "CERTIFICATE")): return "STRUCTURED"
    if "SPAC" in combined or "RIGHT" in combined: return "SPAC_RIGHT"
    return "EQUITY"

def build_instrument_presentation(candidate: dict[str, Any]) -> dict[str, Any]:
    """Build a compact card contract; missing facts remain explicitly unrequested."""
    family = _family(candidate)
    sections = []
    for key, title, fields in _FAMILY_SECTIONS.get(family, []) + _COMMON:
        sections.append({
            "key": key, "title": title, "state": "NOT_REQUESTED",
            "fields": [{"key": field, "value": None, "state": "NOT_RETRIEVED"} for field in fields],
        })
    symbol = candidate.get("symbol")
    source_links = build_official_source_links(candidate, family)
    return {
        "schema_version": SCHEMA_VERSION,
        "template": "instrument_intelligence",
        "theme": {"background": "white", "logo_position": "top_left",
                  "legend_position": "top_right", "card_density": "compact",
                  "individual_instrument_card": True},
        "header": {"title": candidate.get("display_name") or symbol or "Strumento non identificato",
                   "symbol": symbol, "family": family,
                   "exchange": candidate.get("exchange_display") or candidate.get("exchange"),
                   "currency": candidate.get("currency")},
        "data_state": "DISCOVERY_ONLY",
        "sections": sections,
        "source_links": source_links,
        "source_link_policy": {
            "direct_links_require_verified_metadata": True,
            "search_routes_are_not_claimed_as_matched_documents": True,
            "invented_or_guessed_urls": False,
        },
        "charts": [],
        "resource_policy": {"provider_calls": 0, "ohlcv_downloads": 0,
                            "rendering": "CLIENT_OR_EXISTING_RENDERER_ON_DEMAND",
                            "persistence": "NONE"},
        "provenance": {"provider": candidate.get("discovery_source"),
                       "retrieved_at_utc": candidate.get("retrieved_at_utc"),
                       "metadata_status": candidate.get("metadata_status"),
                       "classification_reason": candidate.get("classification_reason"),
                       "relationship_status": candidate.get("relationship_status")},
        "notice": "Scheda iniziale: i dati specialistici non sono stati richiesti o verificati.",
    }
