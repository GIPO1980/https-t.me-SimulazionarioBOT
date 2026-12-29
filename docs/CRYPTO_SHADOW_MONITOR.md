# Market Scanner M5 — PR #84

## Product
On-demand multi-market technical scanner. One provider only: Python yfinance / Yahoo Finance. No continuous polling, no news agents, no mandatory FinRobot, no order execution.

## Universe
- 100 curated Italian equity Yahoo symbols with .MI suffix.
- DAX index (^GDAXI).
- Major official US indices: S&P 500 (^GSPC), Nasdaq Composite (^IXIC), Nasdaq 100 (^NDX), Dow Jones (^DJI), Russell 2000 (^RUT), NYSE Composite (^NYA), PHLX Semiconductor (^SOX).
- Yahoo availability is checked independently for every symbol. The catalog is a watchlist, not a guarantee of current listing status or intraday data coverage. Failed symbols are reported and do not invalidate other results.
- Indexes are official index symbols, not ETF substitutes.

## Data window and quality
- Yahoo Finance via yfinance, rolling start/end window of exactly 8 calendar days, interval=5m, auto_adjust=false (not an unsupported period='8d' parameter).
- Timestamp-aware UTC, finite OHLCV, positive prices, coherent high/low, nonnegative volume, duplicate/order checks, closed bars only.
- Intraday missing intervals fail closed. Exchange overnight/weekend closures are not treated as missing bars.
- No interpolation or synthetic candles. Each symbol is evaluated independently; a failure is reported with its reason.

## Analysis
- Direction by majority vote (at least 2 of 3) across EMA 2/4, 3/6, 4/8.
- Each pair reports current direction and fresh cross-up/cross-down separately.
- Supporting context: RSI(14), MACD(12,26,9), ATR(14), relative volume, prior 32-bar support/resistance, breakout/breakdown proximity, three-candle Fair Value Gaps and current-session opening gap where identifiable.
- Context does not add EMA votes. It adds confirmation/warnings and explains proximity, momentum and participation.
- No Williams fractals: the product prioritizes robust recent-window structure over a complex fractal layer.

## API (Flask; on-demand)
- GET /health
- GET /api/universe
- POST /api/scan with JSON {"telegram":false} for default universe, or {"symbols":["ENI.MI","^GDAXI"],"telegram":false}.
- POST requires X-API-Key matching SCANNER_API_KEY. Health and universe are read-only.
- Telegram output: {"telegram":true}; requires SCANNER_TELEGRAM_ENABLED=true plus TELEGRAM_BOT_TOKEN and TELEGRAM_CHAT_ID. It sends a digest with direction/votes, RSI/MACD, volume ratio, nearest breakout levels, nearest FVG, session gap, warnings and candle UTC. It does not send a message for failed listings.

## State and limits
- SQLite scan idempotency is local and ephemeral by default (/tmp/market_scanner.sqlite). On Render Free, filesystem persistence is not guaranteed. No claim of restart-safe deduplication unless persistent storage is independently provided.
- Render Free can sleep; first request may be delayed. No always-on guarantee.
- Free-only dependencies and providers. No paid APIs, subscriptions or premium infrastructure.
- Signals are technical classifications, not calibrated probabilities, investment advice or orders.

## Validation status
The test suite covers Yahoo contract, data-quality rejection, 3-pair vote payload, context fields, universe, per-symbol error isolation, SQLite dedup and Telegram formatting. Live Yahoo coverage, Telegram delivery and Render runtime must be tested separately before certification.
