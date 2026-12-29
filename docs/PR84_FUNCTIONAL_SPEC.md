# PR #84 — Functional specification: on-demand M5 multi-market scanner

**Status:** functional target for PR #84. This document defines the required product behavior; it does not certify implementation, data coverage, Telegram delivery, CI, or deployment.

## 1. Product boundaries

- On-demand execution only: a scan starts only after an explicit API request. No background polling or continuous monitor.
- One market-data provider: Yahoo Finance through the free Python `yfinance` package, using the existing M5 / rolling 8-calendar-day acquisition policy.
- Free-only dependencies and infrastructure. No paid API, subscription, premium data feed, or paid hosting component.
- No automatic orders and no claims that technical classifications are calibrated probabilities.
- Preserve all existing chart templates and renderers unchanged. New outputs and visualizations must be additive and independently testable.
- Each ticker is evaluated independently. A failure or data-quality rejection for one ticker must not stop the rest of the universe.
- There is **no fixed or default ticker universe**: the former 100-Italian-equity plus DAX/US-index watchlist is retired as a product boundary and must not constrain discovery or analysis. The provider-backed discovery engine is the entry point; any returned instrument can be selected for analysis if it passes the applicable data checks.

## 2. Help, discovery and free symbol resolution

Provide a discoverable **Help / Cerca strumento** entry point. The user can enter a company name, common name, ticker, index, commodity, futures contract or asset category in natural language (for example: `Stellantis`, `rame`, `petrolio`, `oro`, `FTSE MIB`, `indici USA`). No predefined watchlist or fixed asset perimeter applies.

The resolver uses Yahoo Finance discovery through the free Python `yfinance` package. Use the provider's available search/lookup capabilities (including `yf.Search` and, where useful and supported by the installed version, `yf.Lookup`) to broaden discovery across relevant instrument categories. Combine relevant provider result sets without inventing symbols. Return **all relevant results exposed by the provider for the query**, subject to provider result limits, pagination/capabilities and rate limits; do not silently truncate to an arbitrary tiny shortlist. Clearly disclose provider/result limits and allow a refined query when the provider caps results. Do not claim global market exhaustiveness. Never guess a symbol from a hand-written alias alone or silently select the first ambiguous result.

Each result must show, when Yahoo supplies the metadata:
- Display name and exact Yahoo symbol.
- Instrument type and subtype: ordinary equity, ADR/GDR, OTC security, ETF/ETC/fund, index, cash commodity representation, futures contract/continuous future, currency, crypto or other provider category.
- Exchange / market / OTC venue and quote currency.
- Country or listing venue where available.
- Provider description and a clear indication when metadata is missing, ambiguous or contradictory.
- Whether recent M5 bars are available and whether the instrument passes the scanner's data-quality gate. Discovery and historical-data availability are separate checks.
- A concise human-readable explanation of what the instrument is and where it trades, so the user can distinguish (for example) a US ADR from an OTC line or a European ordinary-share listing.

Do not infer ADR, OTC, primary listing, share class or instrument equivalence from ticker suffixes alone. Use provider metadata and, where necessary, conservative venue/ticker heuristics explicitly labeled as inferred; preserve the raw provider fields and confidence/reason. Different venues and instruments remain separate results. Deduplicate only genuinely identical provider instruments, never merely similar company names.

**Ambiguous company names must offer a choice of listings.** For example, a search for Stellantis should distinguish the Milan, Paris and New York listings if Yahoo returns them, showing their actual provider symbols and exchanges. Do not assume that `STLA.MI`, `STLA` or a Paris symbol is valid merely because it looks plausible: provider metadata and a data probe determine the displayed candidates. No listing should be silently treated as equivalent to another.

**Commodities and indices are in scope for free search.** The user may discover cash/index symbols, futures, continuous futures or other Yahoo-supported representations. Clearly label the instrument type and contract/continuous nature where known. Do not substitute an ETF for an official index or a futures contract without explicit labeling and user selection. Different contracts, expiries, exchanges and continuous series are distinct instruments.

Resolver behavior:
1. Normalize the query conservatively (trim, case-fold for matching, preserve the original query).
2. Search Yahoo and collect candidate metadata; handle no-results, provider errors, rate limits and malformed metadata without failing the whole scanner.
3. Rank exact ticker/name and exchange matches ahead of fuzzy matches, but expose ambiguity rather than hiding it.
4. Return the complete relevant provider result set within the provider's documented/observed response limits, with exact symbols and classifications; require explicit selection when multiple materially different listings/instruments match.
5. Probe selected symbol for M5 availability and data quality before presenting it as scan-ready.
6. Only after selection, pass the exact resolved symbol into the existing per-instrument scan pipeline; analysis output must identify the selected instrument and its venue/type so results cannot be confused with another listing.
7. Keep a transparent record of original query, selected provider symbol, exchange/type metadata, and resolution timestamp in the scan result.

Suggested additive API:
- `GET /api/help`: supported query types, examples, and concise usage guidance.
- `GET /api/search?q=...` (or equivalent POST): provider-backed discovery only; return all relevant results available within provider limits, classification and explanatory metadata; must not download M5 history, trigger a full market scan or send Telegram.
- `POST /api/scan`: analyze only explicitly selected exact provider symbols/results. There is no implicit default-watchlist scan. An explicitly supplied list may be analyzed as a user-requested batch. Search and scan remain separate actions.

The search feature must remain on-demand, broad and respectful of provider limits. Do not introduce paid search APIs, background universe crawling, or hidden continuous polling. The former 100-symbol watchlist and fixed index list must not be used as a fallback, hidden cap, default scan target or filter on discovery. A legacy universe endpoint may be retained temporarily for compatibility only if clearly marked as legacy and never used to constrain search or selected-symbol analysis. If Yahoo does not return enough metadata to distinguish candidates safely, ask the user to choose/clarify rather than inventing a mapping.

## 3. Per-ticker result contract

Every requested ticker must produce one result record, including failed or insufficient-data cases. A valid analysis result must expose a complete JSON payload for the existing graphic renderer and the ticker's textual report.

The payload should include, where available:

- Instrument identity: original query (if resolved from search), requested symbol, resolved symbol, name/market metadata, instrument type, exchange, quote currency, timeframe, provider, scan timestamp and candle timestamp in UTC.
- Data quality: expected/available bars, coverage interval, closed-bar status, duplicate count, timestamp ordering, missing-interval diagnostics, OHLCV validation and explicit quality status/reason.
- Directional EMA vote: EMA 2/4, 3/6 and 4/8 individually, each pair's current LONG/SHORT/NEUTRAL state and crossover event separately; majority requires at least two agreeing non-neutral votes.
- Price structure: recent swing highs/lows, support/resistance, range/congestion boundaries, current price and relevant distances.
- GAP analysis: session opening gaps and three-candle Fair Value Gaps, direction, upper/lower boundaries, size, distance from price, and mitigation/absorption state.
- Breakout analysis: nearby levels, distance in price and percent, approach/breach/closed-bar confirmation state, and invalidation level where defined.
- Participation and context: relative volume, RSI(14), MACD(12,26,9), ATR(14), and movement amplitude. These are contextual evidence and warnings, not extra EMA votes.
- Pattern analysis: detected figure, direction, source candles, significance/priority, explanatory definition, and confirmation state. Detection and confirmation must remain distinct; a pattern is not confirmed merely because it appears on the latest candle.
- Rendering payload: timestamped OHLCV series and explicit overlay/annotation coordinates needed by the existing renderer or additive chart modules.
- A per-ticker natural-language technical description, with observed facts separated from interpretation and unconfirmed conditions.

Missing or unreliable fields must be represented explicitly as unavailable/null with a reason; never fabricate or interpolate candles or derived observations.

## 4. Mandatory and conditional visual outputs

- **Main ticker card:** always present for each ticker, including an explicit error/insufficient-data card when analysis cannot be trusted. It summarizes direction, EMA votes, price structure, relevant levels, momentum/volatility, volume and data quality.
- **Individual text description:** always present for each ticker. It must be generated from that ticker's own observations, not copied generic commentary.
- **GAP chart:** render only when one or more relevant session-gap/FVG zones exist. Show zones above/below price, boundaries, distance and mitigation state. Do not emit an empty or misleading chart.
- **Pattern chart:** render only when at least one significant pattern is recognized. Show the relevant candles, pattern name, direction, explanation and confirmation state. Reuse the repository's existing `pattern_engine.py` taxonomy/logic where compatible; do not create a competing duplicate taxonomy. Validate next-bar confirmation against a genuinely subsequent closed candle.
- Preserve existing templates and baseline renderers. New visualizations must use separate/additive modules or wrappers and must not overwrite the old output.

## 5. Telegram: selective, contextual alerts

Telegram is optional and explicitly enabled per scan. It must not send one mandatory message per ticker and must not forward the complete JSON payload.

Telegram selects only information that merits attention and sends a concise, readable textual digest, grouped where useful. Candidate alert conditions include:

- A new LONG/SHORT majority classification or a meaningful change in directional state.
- RSI below 30 (oversold context) or above 70 (overbought context).
- A nearby or newly confirmed breakout/breakdown.
- A relevant nearby FVG/session gap or a material change in its mitigation state.
- A significant candlestick pattern, with confirmation state clearly stated.
- Unusually high/low relative volume or a meaningful participation divergence.
- A material momentum/volatility change supported by RSI/MACD/ATR context.

RSI extremes are **context alerts, not automatic reversal or trading signals**: RSI below 30 can persist during a strong decline; RSI above 70 can persist during a strong advance. Messages must explain the surrounding price structure, EMA direction, volume and confirmation status when available. No alert should imply that an overbought/oversold reading alone means buy/sell.

Alert policy:
- Use only closed M5 candles and data that passes the minimum quality gate.
- Deduplicate by stable ticker/timeframe/closed-candle/alert-condition identity (SHA-256 plus SQLite or the existing equivalent).
- Send only new or materially changed conditions; avoid repeated notifications on every scan while the same condition persists.
- Include ticker, timeframe, UTC candle timestamp, observed condition, relevant values/levels, contextual interpretation and any caveat.
- Failed listings and untrusted data do not generate market alerts. A concise system/data-quality warning may be emitted only when it is itself material and must not be presented as a market signal.
- Telegram disabled means no outbound message and no Telegram side effect.

## 5.1 Telegram-native Discovery and explicit selection

Telegram is a first-class user interface for the same provider-backed Discovery; it is not merely an outbound alert destination.

- Add the private-chat command `/cerca <query>` and document it in `/help`.
- Search uses the same Yahoo resolver and conservative classifications as the API. It is on-demand, serialized, rate-limited per user, and does not download M5 bars, scan instruments, send alerts, or write a catalogue.
- Present every returned candidate in Telegram pages of at most eight entries. Each entry displays the exact Yahoo symbol, display name, category/subtype, exchange/venue, country, currency, and metadata status when available. Inline buttons navigate all pages; no silent top-N truncation is allowed.
- A candidate button is the explicit user selection. Only that callback may pass the exact Yahoo symbol to the existing M5 fetch and quality-gated analysis path.
- If M5 is unavailable or fails quality checks, retain the candidate as a valid Discovery result and report that it is currently not analyzable. Never substitute another listing.
- Search state is scoped to the Telegram user; Discovery is restricted to private chats. A new search replaces that user's previous result set.
- The interactive selection returns a concise M5 analysis in the same chat. It does not send a separate market alert/digest, create an order, or enable background monitoring. Other pre-existing Telegram commands with their own multi-timeframe workflows remain separate and are outside this PR84 M5 scanner path.
- Provider errors, empty results, rate limits and possible provider truncation must be explained. When Yahoo may have reached its result limit, suggest refining the query.
- No Excel catalogue or prebuilt universe is required for this workflow. Excel remains an optional export from the HTTP API.

Acceptance checks:
1. `/cerca Stellantis` returns Yahoo candidates with exact symbols and venue metadata without calling the M5 client.
2. More than eight results can be browsed across pages until every returned candidate is reachable.
3. Only an inline selection starts M5 acquisition for that exact symbol.
4. A selected symbol that fails M5/quality checks is reported as not analyzable; no alternate symbol is auto-selected.
5. The same flow works independently for different private-chat users and never sends Telegram market alerts during Discovery.

## 6. On-demand API and output

The existing Flask API remains the explicit entry point. The scan response should expose, per ticker, the complete JSON analysis, the individual textual description, and references/metadata for charts that were actually generated. Conditional chart fields should be absent or explicitly marked not applicable when no relevant zone/pattern exists.

The scan should continue across individual ticker failures and return a clear aggregate summary (requested, analyzed, rejected/failed, charts produced, alerts selected/sent, and reasons). Do not label the full universe covered or certified unless live per-symbol checks establish it.

## 7. Acceptance criteria

1. A single explicit scan request produces one result/card and one individual text description per requested ticker.
2. The JSON is sufficient to drive the existing renderer without recomputing hidden analysis or guessing missing coordinates.
3. GAP and pattern charts are omitted when there is no relevant qualifying content.
4. Existing rendering templates remain byte-for-byte unchanged unless a separately approved migration is made.
5. Telegram is selective, contextual and opt-in; it can report RSI extremes without misclassifying them as reversal signals.
6. Search/Help accepts company names, tickers, indices, commodities, futures, ADRs, OTC securities and other instrument categories returned by Yahoo, without a predefined watchlist or fixed asset perimeter; all relevant provider results are surfaced subject to provider limits.
7. All relevant returned listings/instruments are shown as separate classified results, including ADR/OTC/ordinary-share distinctions when metadata permits; ambiguous cases require explicit selection and are never silently merged.
8. Search is discovery-only; only explicit selection followed by an explicit scan triggers M5 acquisition/analysis. Search never triggers Telegram.
9. Repeated scans of the same closed candle do not repeatedly notify the same unchanged condition.
10. No alert is generated from an unclosed candle or rejected data.
11. Per-ticker failures are isolated and visible; no missing data is silently repaired or invented.
12. Automated tests cover JSON schema/contract, individual descriptions, conditional chart decisions, resolver ranking/ambiguity, no-result/provider-failure behavior, Telegram selection and deduplication, and data-quality fail-closed behavior.
13. CI, live Yahoo coverage, Telegram delivery and any deployment are reported as separate validation dimensions. No overall PASS or MAIN promotion is claimed before evidence supports it.

## 8. Explicit non-goals

- A fixed/default watchlist or a predefined asset perimeter.
- Continuous monitoring or scheduled polling.
- Automatic execution of trades.
- Paid providers, paid APIs, premium infrastructure or paid rendering services.
- Replacing the existing chart templates.
- Sending a Telegram message for every ticker on every scan.
- Treating EMA, RSI, MACD, a pattern, a GAP or a breakout in isolation as a guaranteed trading instruction.

## 9. Discovery catalog export and metadata identity

The implemented discovery endpoints are:
- `GET /api/help`: help text and supported instrument categories.
- `GET /api/search?q=...`: authenticated Yahoo Search discovery, with a category-specific Yahoo Lookup only when the query explicitly names an asset class; returns all unique exact provider instruments exposed within each requested limit, sorted by relevance without silently choosing one.
- `GET /api/search/export.xlsx?q=...`: exports the same cached query result to an in-memory Excel workbook. It does not write to the server filesystem, MEGA or SQLite.

Excel routing sheets: `EQUITIES`, `ADR_GDR`, `OTC`, `ETF_ETC_FUND`, `INDICES`, `COMMODITIES`, `FUTURES`, `CURRENCIES`, `CRYPTO`, `OTHER`, `ALIASES_RELATIONS`, `PROVIDER_AUDIT`, `MANIFEST`. Raw Yahoo metadata is preserved as JSON in the workbook. The ADR/GDR classification is conservative and requires explicit provider description; a generic Yahoo EQUITY result is not automatically called an ADR.

Stable IDs:
- `listing_id = SHA256(exact Yahoo symbol | exchange)`
- `instrument_id = SHA256(exact Yahoo symbol | exchange | Yahoo quoteType)`
- `entity_id = SHA256(normalized provider display name)`

Entity/name grouping is only a reconciliation hint, not legal issuer identity. ADR/ordinary-share equivalence, corporate issuer relations and ETF exposure must be evidenced separately. The detailed relational mapping and SQLite schema are in `docs/PR84_CATALOG_SCHEMA.md`.

Discovery uses one Yahoo Search request for an uncached query, requests up to 100 quotes, and does not query OHLCV/M5. An in-process cache retains at most eight queries for five minutes and serializes concurrent search calls. Category-specific Lookup is invoked only for explicit ETF/ETC/fund, index, futures, currency or crypto queries; ordinary company/ticker searches use Search alone. A result count equal to the requested provider limit is flagged as possibly truncated; the system never claims exhaustive global coverage. M5 availability remains explicitly NOT_CHECKED until the user selects the exact result and requests a scan.

SQLite is not created or written by discovery. Excel is a portable export for review and user-controlled consolidation into the MEGA master. A later SQLite materialization requires separate approval and should be built from the stable IDs and preserved provider observations.

## 10. CI resource budget

A focused CircleCI job is added for the PR84 feature branch only. It uses one small executor, no parallelism, a minimal pinned test-dependency file, a pip download cache keyed by that file, and deterministic unit tests only. It makes no live Yahoo requests and does not install the full production requirements. The CANDLE M1, trend-chart and chart-raster GitHub workflows are path-scoped so they do not consume runners for PR84-only files. The general pull-request validation remains active as the broad regression safety net. No unrelated workflow is disabled.



## 5.2 Typo-Tolerant Semantic Discovery

The /cerca resolver must interpret asset-class intent separately from the issuer, instrument name or ticker. Category words and synonyms (including Italian and English forms such as ADR/GDR, ETF/ETC, OTC, index/indici, futures, commodities/materie prime, currencies/valute and crypto/criptovalute) are parsed independently from the search phrase and must not be required to appear in the legal instrument name.

- Preserve the exact user query for audit/display, while sending the normalized name phrase to Yahoo Search. Yahoo fuzzy-query capability may be used, but it is not proof of identity.
- Compare returned provider names and descriptions against the query using conservative typo-tolerant matching. A likely spelling correction is displayed as a suggestion with the original text, proposed provider name and match evidence; never silently rewrite the user's query or Yahoo symbol.
- A typo correction is valid only as a candidate match when Yahoo actually returns the corresponding instrument. Do not invent a ticker, issuer, ADR/GDR or relationship from spelling similarity alone.
- Requested asset class is a separate constraint. Mark each result as matching, non-matching or unverified against the requested category. Do not label an ordinary share as an ADR merely because the query contains ADR.
- ADR/GDR candidates must be classified from explicit provider metadata or independently documented depositary evidence. Ordinary shares and depositary receipts remain separate exact listings.
- Related issuer/listing/depositary-receipt records may be displayed as candidate relationships only when supported by provider metadata or documentary evidence. Record the evidence source and verification state; name similarity alone remains an unverified hint.
- If multiple plausible candidates remain, show them separately and require explicit user selection. If no category-confirmed result exists, say so and optionally show clearly separated related/context candidates.
- Telegram must display the original query, any suggested correction, category match status and exact Yahoo symbol/venue. Pagination remains complete.
- Discovery and spelling correction never invoke OHLCV/M5, Telegram alerts, scans or order execution. M5 remains gated behind explicit selection of the exact result.

Acceptance checks:
1. /cerca ADR Prismian preserves the original query, searches the issuer phrase independently from the ADR category, and can suggest Prysmian only if Yahoo returns matching provider evidence.
2. The correction is labelled as a suggestion; the user query and provider ticker are never silently changed.
3. /cerca ETF QTEX treats ETF as requested category and QTEX as issuer/underlying text; an ordinary QTEX equity is not presented as an ETF match.
4. ADR/GDR and ordinary share listings are separate candidates; relations are explicitly verified or marked as unverified.
5. Multiple plausible results require explicit selection; no M5 request occurs during discovery or correction.


## 11. Instrument Intelligence presentation layer

Discovery results include a compact `presentation` contract generated locally by `crypto_shadow/presentation.py`. It selects an instrument-family template (ETF, warrant, ADR/GDR, bond, future, option, preferred share, structured product, SPAC/right or ordinary equity) and exposes the sections and fields relevant to that family.

- The presentation contract preserves the established visual hierarchy: white background, logo top-left, legend top-right, compact individual instrument cards.
- ETF cards reserve sections for holdings/weights, sector and geographic exposure, benchmark/replication, costs and structural risks.
- Warrant cards reserve contract terms (strike, expiry, exercise ratio/style), status, intrinsic/time value and dilution.
- Other families receive their own relevant contract, valuation, calendar and risk sections.
- Missing facts remain `NOT_RETRIEVED`; sections remain `NOT_REQUESTED` until an explicit, evidence-backed detail request. No strike, expiry, holdings or other contract facts are inferred from a ticker.
- The discovery response does not claim that specialist facts have been retrieved: `data_state=DISCOVERY_ONLY`. Source/provenance metadata is retained.
- This is a presentation contract for the existing renderer/API consumer, not a new heavyweight graphics engine. It makes no provider calls, OHLCV downloads, image generation, filesystem writes or database writes. Charts are absent until real chart data is explicitly requested and available.
- Specialist data adapters (SEC/issuer documents, ETF issuer holdings and other free authoritative sources) are separate follow-on work. Each must preserve source URL, effective date, retrieval time and verification state; conflicts and missing facts must fail visibly rather than be guessed.
- CircleCI tests the pure presentation contract with local fixtures; no live provider calls or chart rendering are performed.


## 12. Documentazione ufficiale: link-first, estrazione selettiva

Il comportamento predefinito di Instrument Intelligence privilegia la documentazione ufficiale dell'emittente o dell'autorità competente, evitando di duplicare interi dataset quando il documento originale è già consultabile.

- La scheda presenta, quando disponibili e verificati, link diretti alla pagina dello strumento, holdings ufficiali, factsheet, prospetto, contratto e Investor Relations.
- Per famiglie con documentazione SEC (tra cui warrant, ADR/GDR, obbligazioni, strumenti strutturati e SPAC/diritti), può essere fornito un URL di ricerca SEC EDGAR costruito usando l'identificativo/ticker esatto. La ricerca EDGAR è etichettata come percorso di ricerca, non come filing già identificato.
- Un URL diretto è incluso soltanto quando proviene da un campo esplicito di fonte e risulta marcato come verificato. Non si costruiscono URL di emittenti o holdings per somiglianza del nome.
- Se il link specifico non è disponibile, la scheda dichiara NOT_FOUND_NO_LINK_INVENTED; non mostra un collegamento generico spacciandolo per documento dello strumento.
- La scheda conserva etichetta, URL, tipo di collegamento e stato. La data del documento e la data di verifica del link devono essere mostrate solo se fornite dall'evidenza.
- L'estrazione di strike, scadenze, rapporti di esercizio, holdings, pesi e classificazioni è selettiva e subordinata alla necessità dell'analisi o alla richiesta di approfondimento. Non è un prerequisito per la Discovery.
- Quando l'estrazione è eseguita, ogni dato deve mantenere la propria provenienza e lo stato di verifica; in caso di conflitto tra documenti, la scheda espone il conflitto senza sovrascrivere la storia.

La generazione grafica resta automatica per i dati acquisiti e validati: non si generano grafici da valori non recuperati, non verificati o dedotti. I grafici di distribuzione ETF si basano sui file ufficiali holdings quando disponibili; le schede warrant privilegiano timeline contrattuale e payoff teorico solo quando tutte le condizioni necessarie sono verificate.
