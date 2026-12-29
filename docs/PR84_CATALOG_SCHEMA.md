# PR84 instrument catalog and SQLite reaggregation contract

## Operating model

Yahoo Finance Search is queried only after an explicit user search. The resolver returns all unique quote records exposed by the provider within the requested provider limit. It does not fetch M5 history, invoke Telegram, or crawl an instrument universe in the background.

The Excel export is generated in memory from the current search response. It is a portable interchange/export file, not a server-side persistent master: Render Free storage is ephemeral and no MEGA write is performed. The user can merge reviewed exports into the MEGA master. SQLite is not created or written by discovery.

## Excel sheets

- `EQUITIES`: provider equity results not explicitly identified as ADR/GDR or OTC.
- `ADR_GDR`: only results whose provider description explicitly identifies a depositary instrument.
- `OTC`: OTC/Pink/OTCQX/OTCQB/grey-market venue results. An OTC depositary receipt is also routed to `ADR_GDR` as a secondary category, while retaining OTC as its primary venue classification.
- `ETF_ETC_FUND`: ETFs, ETCs and mutual funds.
- `INDICES`: indices.
- `COMMODITIES`: provider-classified commodity representations.
- `FUTURES`: futures contracts and continuous futures (kept distinct by exact Yahoo symbol).
- `CURRENCIES`, `CRYPTO`, `OTHER`: remaining provider categories.
- `ALIASES_RELATIONS`: candidate-to-entity grouping hints; a shared name is not proof of common issuer.
- `PROVIDER_AUDIT`: raw provider observations, query and retrieval timestamp.
- `MANIFEST`: provider, query, result count, requested limit and coverage caveat.

## Stable identifiers

- `listing_id = SHA256(exact Yahoo symbol | exchange)`
- `instrument_id = SHA256(exact Yahoo symbol | exchange | Yahoo quoteType)`
- `entity_id = SHA256(normalized provider display name)`

`entity_id` and `relationship_group_id` are grouping hints only. They do not assert that two securities have the same legal issuer. The export stores raw Yahoo quote metadata as JSON so future normalization can be repeated without re-querying the provider.

## SQLite schema to use only after explicit approval

- `entities(entity_id PRIMARY KEY, display_name, normalized_name)`
- `instruments(instrument_id PRIMARY KEY, entity_id, quote_type, category, subtype, first_seen_utc)`
- `listings(listing_id PRIMARY KEY, instrument_id, yahoo_symbol, exchange, exchange_display, currency, country)`
- `provider_observations(observation_id PRIMARY KEY, instrument_id, listing_id, query, retrieved_at_utc, raw_metadata_json, metadata_status, classification_reason)`
- `instrument_relations(relation_id PRIMARY KEY, left_instrument_id, right_instrument_id, relation_type, evidence_source, confidence, verified_at_utc)`

Use append-only observations and unique stable identifiers. Do not silently overwrite provider metadata. An issuer/ADR/ordinary-share relationship is inserted only when separately evidenced; ETF holdings are exposure relations, never identity equivalence.

## Resource policy

- One Yahoo Search call per uncached query; an additional category-specific Yahoo Lookup is used only when the query explicitly asks for ETFs/ETCs, mutual funds, indices, futures, currencies or crypto. No M5 history call during discovery.
- Request at most 100 quote records per Search/Lookup request; do not pretend this is a global universe or provider pagination.
- In-process cache: 8 query keys, 5-minute TTL; no persistent cache/database writes.
- Excel is generated in memory and returned as a download; no server filesystem writes.
- Search cache is bounded and discovery requests are serialized to avoid concurrent duplicate Yahoo calls.
- CircleCI: one small executor, no parallelism, no live Yahoo requests, minimal pinned test dependencies, pip download cache keyed by the CI requirements file. Run only on the PR84 feature branch. Do not install the full production requirements for this focused test job. The unrelated CANDLE, trend-chart and raster GitHub Actions are path-scoped away from PR84-only changes; the general PR validation remains active.
- Keep the general pull-request validation active. Scope specialized workflows to their own source/test paths rather than running them for every PR.


## Instrument Intelligence presentation contract

Discovery API candidates expose a `presentation` object built locally from provider metadata. It is a renderer-ready view model, not an assertion that specialist data is already available.

- Family-specific sections cover ETF holdings/exposures, warrant contract terms, ADR/GDR depositary ratios, bond terms/yields/credit, futures contract/calendar/margins, option terms/Greeks, preferred shares, structured products and SPAC/right events.
- The card records visual tokens for the existing white-background hierarchy, top-left logo, top-right legend and compact per-instrument layout.
- Fields are explicitly `NOT_RETRIEVED`, and sections `NOT_REQUESTED`, until a separate on-demand adapter supplies evidence and provenance.
- No chart, OHLCV, provider request, persistence or filesystem side effect is created by the presentation builder.
- Do not infer a warrant from a ticker suffix; classification must use provider instrument metadata or documented evidence.


## Official source links and link-first policy

Instrument Intelligence uses a link-first policy to avoid needless extraction and duplicate storage of data already published by issuers or regulators.

- Direct instrument, holdings, factsheet, prospectus, contract and investor-relations URLs are included only when explicit source metadata marks the exact URL as verified.
- SEC EDGAR search routes may be generated for relevant instrument families using the exact symbol/identifier. They are labeled as search routes, never as a matched filing.
- Missing direct links remain explicitly NOT_FOUND_NO_LINK_INVENTED. No issuer or holdings URL is guessed from a ticker, name or domain pattern.
- Each source link carries a label, URL and provenance status. Document date and last-link-check date are displayed only when evidence supplies them.
- Full extraction is selective: only fields needed for analysis or explicitly requested are parsed. Discovery does not download prospectuses, holdings or OHLCV.
- If extracted evidence conflicts across documents, preserve both observations and show CONFLICT; do not silently replace historic terms.
- Automatic charts are generated only from retrieved and validated data. ETF distribution charts require official holdings data; warrant payoff charts require verified contract terms and inputs.
