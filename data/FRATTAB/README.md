# FRATTAB — archivio storico e indice condiviso scanner

**Destinazione canonica:** GitHub `main`, `data/FRATTAB/`.

## Stato iniziale verificato
- 161 strumenti letti da `data/equity_master.csv` su main.
- 2.898 righe nella matrice copertura: 161 strumenti × 9 timeframe × 2 lati BID/ASK. W1 è derivato da D1, non dichiarato nativo.
- 1.449 righe nell'indice di ricerca: 161 strumenti × 9 timeframe.
- 7 scanner censiti: FRATTALI, LONG, SHORT, TREND, CANDLE, BANDS_CLOUD, GAP_FAKE.
- Prysmian PRY.MI / ISIN IT0004176001: mapping provider dichiarato `pryiteur`, data iniziale provider 2020-12-17; da verificare prima di acquisire.
- **Zero barre OHLC dichiarate scaricate. Zero indicatori/cache dichiarati costruiti.** Stato iniziale deliberatamente pending.

## File
- `instrument_catalog.csv`: anagrafica e mapping per strumento.
- `coverage_master.csv`: matrice BID/ASK/timeframe, stato e misure.
- `scan_index.csv`: indice rapido strumento × timeframe, finestre disponibili, qualità, cache e prontezza scanner.
- `scanner_requirements.csv`: input, feature e indici riutilizzabili per ciascuno scanner.
- `feature_readiness.csv`: 21.735 righe strumento × timeframe × feature, con stato, priorità, parametri/versione, righe calcolate, tempi e byte cache.
- `acquisition_benchmark.csv`: misure reali di download, decodifica, validazione, aggregazione, indicizzazione, upload e spazio.
- `scanner_benchmark.csv`: tempi di ricerca iniziale per scanner, riduzione dei candidati, letture disco, cache hit, feature riutilizzate e durata totale.
- `SCHEMA.md`: contratto dati e regole di ricerca.

## Ottimizzazione della ricerca iniziale
Lo scanner non deve scansionare file storici a tentativi. Prima consulta `scan_index.csv` per restringere universo, timeframe e intervallo temporale; poi legge solo le partizioni necessarie. Riutilizza indicatori e indici già marcati BUILT/VERIFIED. Se manca una feature, la richiede al processo condiviso e non ricostruisce autonomamente l'intero storico.

W1 viene costruito da D1 soltanto dopo la validazione della serie giornaliera; non viene attribuita a Dukascopy una copertura W1 nativa in assenza di conferma.

## Misure
Ogni batch registra tempo e byte per fase. Non inserire tempi stimati nella colonna dei tempi reali. I campi vuoti significano non misurato. Il primo benchmark sarà un pilota controllato, non un download pluriennale.

## Conservazione
Raw append-only; BID/ASK separati; valuta originale; timestamp UTC; nessuna interpolazione o sostituzione silenziosa. Le serie aggregate sono etichettate DERIVED e conservano origine e regola di aggregazione. I dati OHLC grezzi di grandi dimensioni non vanno versionati in Git: Git contiene schema, cataloghi, indici compatti e report; lo storage OHLC è previsto su MEGA DATA quando l'accesso sarà effettivamente disponibile.
