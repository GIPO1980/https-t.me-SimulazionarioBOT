# Politica PREMIUM — storicità completa e copertura verificabile

**Versione:** 1.0
**Data:** 30 novembre 2026
**Stato:** requisito consolidato; implementazione tecnica e copertura da verificare
**Riferimento:** `docs/MARKET_DATA_HISTORY_STANDARD.md`

## 1. Perimetro che non si modifica automaticamente

- La lista concordata resta quella di `data/premium_underlyings.csv`: **63 righe**.
- Il file registra attualmente **18** righe con ISIN sottostante documentato direttamente da schede Vorvel, **44** con ISIN proveniente dal catalogo interno e ancora da riconciliare, e **1** riga senza ISIN/ticker pubblico verificato (SpaceX RG-A).
- La riga non verificata resta nel registro per tracciabilità, ma non è un sottostante quotato operativo e non deve ricevere prezzi inventati.
- I quattro certificati commodity (Natural Gas, Gold, Crude Oil, Silver) sono un registro separato in `config/commodities_premium.yaml`; non alterano le 63 righe azionarie.
- Nessun titolo, ISIN, ticker, certificato o future viene aggiunto, sostituito o rimosso automaticamente. Ogni modifica al perimetro richiede approvazione esplicita e tracciabilità della versione.

## 2. Che cosa significa “storicità completa”

Per ogni sottostante PREMIUM si deve raccogliere e conservare **tutto lo storico realmente recuperabile e autorizzato dalla fonte**, a partire dalla prima data disponibile verificata. “Completo” non significa storia infinita né autorizza a ricostruire dati mancanti: la data iniziale, la granularità e i limiti della fonte devono essere dichiarati.

La copertura deve essere valutata separatamente per ciascun timeframe richiesto:

- 1m e 5m: barre native della fonte, se disponibili e autorizzate;
- 15m e 1h: barre native oppure aggregazioni OHLCV da barre 5m complete;
- 4h: barre native oppure aggregazioni da barre intraday complete, con calendario e fuso orario corretti;
- Daily: barre giornaliere native oppure aggregazioni da intraday complete, distinguendo sempre sessioni e close ufficiali;
- Weekly: barre settimanali native oppure aggregazioni da daily completi, rispettando festività e settimane di negoziazione.

Una timeframe derivata deve essere etichettata come aggregata, con timeframe sorgente e regola di aggregazione. Non si può creare una barra valida quando mancano componenti necessari. Un close daily non colma un vuoto intraday; una barra 30m non diventa sei barre 5m; nessuna interpolazione o riempimento sintetico è ammesso.

## 3. Metadati obbligatori per ogni osservazione

Conservare, quando forniti dalla fonte:

- identificativo stabile dello strumento e ticker usato presso la fonte;
- ISIN sottostante e, separatamente, ISIN del certificato;
- mercato, valuta, unità e fuso orario;
- timestamp della barra/sessione e timestamp UTC di acquisizione;
- provider, endpoint o URL, piano/fonte e natura del dato (reale, ritardato, indicativo);
- timeframe nativo o derivato, timeframe sorgente e regola di aggregazione;
- OHLCV e campi grezzi disponibili;
- stato di qualità, completezza, duplicati e anomalie;
- versione dello schema e identificativo del processo di raccolta.

Il timestamp della quotazione non deve essere sostituito con quello di acquisizione. Se la fonte non fornisce un campo, registrarlo come sconosciuto/null, non inventarlo.

## 4. Integrità, conservazione e recupero

1. Gli archivi storici canonici sono append-only: niente TTL, sovrascrittura, compattazione distruttiva o cancellazione di righe.
2. Ogni acquisizione è idempotente: la chiave di deduplicazione deve includere strumento, timeframe e timestamp della barra, oltre alla fonte quando necessario.
3. I backfill devono essere registrati come tali, mantenendo provider, periodo richiesto, periodo effettivamente restituito e timestamp di acquisizione.
4. Un backfill da un provider diverso resta attribuito al provider reale; non può essere etichettato come fonte originale.
5. Le correzioni di schema sono additive, versionate e reversibili; gli originali restano leggibili.
6. Il recupero dei gap è consentito solo da una fonte che fornisca davvero il periodo mancante e con diritti d'uso verificati. In caso contrario il gap resta esplicito.
7. Le serie raw e le serie aggregate devono essere distinguibili e riproducibili.

## 5. Registro di copertura per titolo e timeframe

Il registro/report PREMIUM deve mostrare una riga per ogni combinazione strumento × timeframe, almeno con:

- stato: `NOT_STARTED`, `COLLECTING`, `PARTIAL`, `GAP_DETECTED`, `SOURCE_LIMITED`, `BLOCKED_RIGHTS`, `VERIFIED_COMPLETE`;
- prima e ultima data effettivamente archiviate;
- numero di barre e intervallo atteso;
- percentuale di copertura solo quando il calendario di mercato consente un denominatore attendibile;
- gap massimo, gap rilevati e sessioni mancanti;
- fonte, natura del dato, timeframe sorgente e modalità native/aggregate;
- limite storico dichiarato dal provider e motivazione dei periodi non disponibili;
- data dell'ultima verifica e versione del collector.

`VERIFIED_COMPLETE` è ammesso solo per il periodo dichiarato e verificato, con calendario, sessioni, timestamp, continuità, duplicati e diritti d'uso controllati. Non significa copertura di periodi che nessuna fonte rende disponibili.

## 6. Stato tecnico noto al 30 novembre 2026

Questa sezione fotografa il codice esaminato, non certifica la copertura dei dati già archiviati:

- `equity_price_collector.py` richiede a Yahoo Finance `period=5d` e `interval=5m`; archivia le barre 5m chiuse restituite. Il recupero da questa singola richiesta non equivale a uno storico completo multi-anno.
- Il fallback Stooq presente nel collector è daily (1d) ed è limitato alle materie prime catalogate; non è una fonte intraday sostitutiva.
- `equity_history_provider.py` legge il ledger USA 5m e accetta le barre recenti entro una finestra di 14 giorni; espone 5m e aggregazioni 15m/1h. Non implementa da solo uno storico illimitato né i timeframe 1m, 4h, Daily e Weekly.
- Il workflow `.github/workflows/equity-price-collector.yml` tenta la raccolta ogni cinque minuti nei giorni feriali e verifica test mirati prima di acquisire.
- Questi componenti sono una base di raccolta continua, ma **non dimostrano ancora storicità completa PREMIUM per tutti i titoli e timeframe**.

Non dichiarare una copertura effettiva finché gli archivi non sono misurati strumento per strumento. Non cancellare o riscrivere gli archivi esistenti durante l'adeguamento.

## 7. Gate per dichiarare il PREMIUM operativo sullo storico

Un sottostante PREMIUM può essere dichiarato completo soltanto quando:

1. identità ticker/ISIN e mercato sono riconciliati, oppure l'eventuale incertezza è esplicitamente bloccata;
2. fonte, limiti storici e diritti d'uso sono verificati;
3. il backfill disponibile è stato acquisito e validato senza fabbricare barre;
4. la raccolta incrementale continua senza duplicati e con monitoraggio dei gap;
5. ogni timeframe richiesto ha stato, intervallo coperto e provenienza dichiarati;
6. i test automatici di parsing, deduplicazione, append-only, aggregazione e copertura sono verdi;
7. il report distingue strumenti completi, parziali, bloccati e non quotati.

Il PREMIUM mantiene il proprio perimetro concordato anche se la copertura è parziale: la mancanza di dati deve produrre uno stato trasparente, non l'esclusione silenziosa del titolo.

## 8. Direttive operative consolidate

- Priorità esclusiva a fonti gratuite e open source o a endpoint pubblici utilizzabili senza abbonamento. Non acquistare piani e non richiedere pagamenti.
- Sono accettabili dati ritardati anche di ore o giorni per il recupero storico, purché il ritardo, il timestamp di mercato e la data di acquisizione siano dichiarati.
- Per ogni timeframe si recupera tutta la profondità realmente disponibile e autorizzata; non si impone un limite artificiale più corto.
- Avviare la ricognizione e il backfill per priorità: 63 sottostanti PREMIUM, poi il resto del catalogo.
- La matrice tecnica dei provider e i relativi limiti sono in [docs/FREE_HISTORICAL_DATA_SOURCE_MATRIX.md](FREE_HISTORICAL_DATA_SOURCE_MATRIX.md).
- Yahoo Finance/yfinance e Stooq sono candidati gratuiti da qualificare per singolo mercato/ticker e per i diritti d'uso; Alpha Vantage gratuito non offre intraday storico secondo la documentazione consultata; EODHD intraday non è considerato gratuito senza prova del piano.
- Nessun provider candidato diventa automaticamente fonte approvata. Se i termini non consentono chiaramente la raccolta/conservazione/uso previsto dal bot, resta bloccato; niente scraping indiscriminato.
- Il codice deve proseguire con le fonti già autorizzate e non deve attendere ulteriori decisioni per documentare, misurare e testare ciò che è già disponibile.

Non sono autorizzati abbonamenti o spese senza una nuova approvazione esplicita.
