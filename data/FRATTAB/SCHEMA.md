# FRATTAB — schema condiviso

## Chiave dati
`instrument_key | provider | provider_instrument_id | exchange/MIC | currency | timeframe | price_side | bar_timestamp_utc | schema_version`.

## Campi OHLCV canonici
instrument_key, provider, provider_instrument_id, exchange/MIC, currency, timeframe, price_side, bar_timestamp_utc, open, high, low, close, volume, volume_unit, volume_semantics, origin (NATIVE/DERIVED), source_timeframe, aggregation_rule, quality_status, gap_status, duplicate_status, source_reference, raw_sha256.

## Indice scan_index
Una riga per strumento/timeframe. Deve contenere stato mapping, disponibilità nativa/derivata, prima/ultima barra, barre valide, gap, qualità, stato cache indicatori/pattern/sessioni, barre di warm-up, search_ready e ultimo aggiornamento. Serve a selezionare solo i segmenti candidati prima di aprire i dati storici.

## Feature condivise da precomputare una sola volta
- Base: OHLC, range, body, wick, returns, log returns, rolling volatility, volume statistics.
- Indicatori: EMA/SMA, RSI, MACD, ATR, Bollinger Bands, Ichimoku components; parametri versionati.
- Struttura: swing/pivot, trendline candidates, breakout/retest candidates.
- Pattern: candlestick single/multi-bar, gap/session discontinuities, false-break candidates.
- Calendario: exchange sessions, holidays, timezone, session open/close, previous close.
- Frattali: rolling windows, sequence fingerprints, analog candidates e forward outcome windows.

Non tutte le feature devono essere calcolate su ogni timeframe per default: scanner_requirements definisce priorità e necessità. Il motore comune calcola ciascuna feature una volta e la rende disponibile agli scanner.

## Timeframe settimanale

W1 è un timeframe derivato da D1 dopo la validazione delle barre giornaliere e del calendario/sessione. Non attribuire W1 come nativo Dukascopy senza una fonte esplicita che lo confermi.

## Feature readiness

`feature_readiness.csv` contiene una riga per strumento/timeframe/feature. Registra gruppo, priorità, versione parametri e algoritmo, origine/timeframe sorgente, stato, intervallo calcolato, righe, secondi di calcolo e byte dell'indice/cache. Stati iniziali NOT_BUILT; non dichiarare una feature disponibile finché non è calcolata e validata. Le feature non necessarie a uno scanner/timeframe possono essere marcate NOT_REQUIRED dopo aver definito la matrice di dipendenza.

## Regole di cache e ricerca
- Cache key include strumento, provider, venue, currency, timeframe, parametri, versione algoritmo e intervallo dati.
- Aggiornamenti incrementali: ricalcolare solo barre nuove e la coda necessaria per warm-up; invalidare solo cache dipendenti da dati/parametri cambiati.
- Ricerca in due fasi: (1) scan_index/feature index per filtrare candidati; (2) lettura mirata delle partizioni OHLCV.
- Usare partizioni per strumento/timeframe/anno e timestamp ordinati; non caricare tutto il campione in RAM.
- Ogni scanner consuma il medesimo feature store e non conserva copie complete.

## Stati
NOT_MAPPED, SOURCE_MAPPING_PENDING, SOURCE_COVERAGE_DECLARED_NOT_DOWNLOADED, NOT_STARTED, COLLECTING, PARTIAL, GAP_DETECTED, SOURCE_LIMITED, BLOCKED_RIGHTS, VERIFIED_COMPLETE. Feature: NOT_BUILT, BUILDING, BUILT_UNVERIFIED, VERIFIED. Solo VERIFIED è idoneo all'uso certificato.

## Benchmark acquisizione e ricerca scanner

`acquisition_benchmark.csv` registra tempi e byte di ogni fase di acquisizione/normalizzazione/validazione/aggregazione/trasferimento. `scanner_benchmark.csv` misura il tempo di lookup dell'indice, filtro candidati, partizioni aperte, righe e byte letti, cache hit, feature riutilizzate o calcolate, tempo di scansione e totale. Il confronto tra baseline e versioni successive quantifica il risparmio reale. Non inserire tempi stimati come misure reali.

## Benchmark
Registrare tempi reali di request/download, decode, normalize, validate, aggregate, index build, MEGA upload e totale; byte raw/decoded/normalized/derived/compressed; barre valide/gap/duplicati/errori; hash e status. Nessun tempo stimato va spacciato per misurato.

## Regole
BID/ASK distinti, valuta originale, timestamp UTC, nessun merge di venue/strumenti, nessuna interpolazione, nessuna correzione OHLC automatica. Segnali operativi non inferiori a 15m; M1/M5 solo contesto/timing. Raw append-only.
