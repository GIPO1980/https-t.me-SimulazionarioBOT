# USA PREMIUM — selezione e priorità trendline

**Stato:** modalità di scansione USA introdotta; maturazione dello storico OHLCV in corso.
**Comando dedicato:** /trend USA, con filtri opzionali LONG e SHORT.
**Regola guida:** la trendline è il criterio ordinatore principale; gli altri scanner confermano o segnalano conflitti, non trasformano un setup debole in breakout confermato.

## 1. Universo

La modalità USA usa esclusivamente config.yaml → watchlist_us. Non include automaticamente indici, titoli italiani o materie prime. L'universo attuale è la watchlist USA già mantenuta nel repository; non aggiungere simboli solo perché sono volatili o popolari.

La watchlist viene confrontata con data/equity_master.csv per controllare identità, mercato e valuta quando disponibili. Un simbolo non abbinato o con dati insufficienti viene segnalato/escluso, non sostituito con un titolo simile.

## 2. Fonti e timeframe

| Timeframe | Fonte primaria | Regola |
|---|---|---|
| Weekly | Yahoo Finance tramite yfinance | Regime alto, direzione e allineamento; feed non ufficiale; Stooq weekly aggregato come fallback EOD |
| Daily | Yahoo Finance tramite yfinance | Trend principale, EMA20/50, variazione 2 mesi, trendline e swing |
| 1h | Snapshot USA recente da GitHub Contents API, aggregato da 5m se maturo | Solo bucket completi; altrimenti Yahoo dichiarato |
| 15m | Snapshot USA recente da GitHub Contents API, aggregato da 5m se maturo | Solo gruppi completi di 3 barre 5m; altrimenti Yahoo dichiarato |
| 5m | Snapshot recente data/equity_price_history_us_recent.jsonl, letto via GitHub Contents API autenticata; archivio canonico data/equity_price_history_us.jsonl | Barre chiuse con OHLCV reali; altrimenti Yahoo dichiarato |
| 1m | Yahoo Finance tramite yfinance | Solo timing/contesto; non è presente nello storico proprietario e non è requisito macro |

Yahoo Finance è una fonte gratuita non ufficiale, soggetta a ritardi, rate limit e cambiamenti. In caso di errore sul Weekly si prova Stooq daily e si aggregano soltanto settimane complete W-FRI; questo resta un dato EOD, non intraday. Il sistema deve mostrare la provenienza effettiva di ogni timeframe. Non mescolare silenziosamente fonti diverse e non chiamare "storico proprietario" una barra Yahoo appena scaricata.

### Archivio storico: limite reale verificato

Il repository mantiene il ledger generale data/equity_price_history.jsonl e, per la modalità USA PREMIUM, un ledger dedicato data/equity_price_history_us.jsonl (append-only, non SQL), più una cache derivata degli ultimi 14 giorni data/equity_price_history_us_recent.jsonl. Alla verifica del 29 novembre 2026:
- il ledger generale conteneva 1.024 righe: 143 baseline YEAR_ZERO e 881 osservazioni 5m;
- le 881 osservazioni storiche erano close/volume senza OHLC completo; nessuna era utilizzabile come candela OHLCV;
- il ledger USA dedicato è stato inizializzato vuoto e riceverà solo nuove barre 5m OHLCV reali di azioni NASDAQ/NYSE;
- le righe legacy non vengono convertite in OHLC sintetico.

Il collector è stato aggiornato per appendere open, high, low, price (close) e volume soltanto per barre 5m chiuse e valide. Le righe precedenti restano immutate. Il collector scrive sia il ledger generale sia quello USA dedicato, con guardia append-only su entrambi, e aggiorna atomicamente la cache recente a 14 giorni. La cache è derivata e ricostruibile; non sostituisce l’archivio append-only.

**Vincoli Render importanti:** il repository è privato e il servizio Render ignora i cambiamenti in data/** per non fare un deploy ogni 5 minuti. Inoltre il servizio attuale usa il piano Free: Render lo sospende dopo 15 minuti senza traffico in ingresso e il riavvio può richiedere circa un minuto; quindi non è un servizio always-on garantito. Perciò il file locale incluso nell'ultima build non si aggiorna automaticamente quando GitHub Actions aggiunge nuove righe. Il lettore supporta la lettura live della cache recente tramite GitHub Contents API autenticata, ma richiede il secret Render EQUITY_US_HISTORY_TOKEN con un fine-grained token di sola lettura (Contents: Read) sul repository. Il token non va mai salvato nel repository o inviato in chat. Finché il secret non viene configurato, Render usa solo lo snapshot locale e, quando è stale, ricade su Yahoo: non può dichiarare il ledger aggiornato.

Il lettore del ledger:
- ignora YEAR_ZERO, righe legacy close-only, barre future/incomplete e record oltre la finestra di 14 giorni;
- usa 5m nativi;
- aggrega 15m soltanto con 3 barre 5m complete e 1h soltanto con 12 barre 5m complete;
- rispetta l'allineamento sessione USA (apertura 09:30 New York);
- applica un controllo di freschezza al timeframe aggregato;
- se la copertura non basta, restituisce nessun dato al provider ledger e consente il fallback Yahoo, marcandone la fonte.

Soglie minime attuali del lettore: 8 barre complete per timeframe; freschezza massima 30 minuti (5m), 45 minuti (15m), 90 minuti (1h). La presenza di 8 barre 1h richiede circa 8 ore di sessione con 5m completi. Nessun timeframe viene ricostruito per interpolazione.

## 3. Processo di selezione

1. **Pre-screen multi-scanner:** usare /TOP per aggregare i risultati reali delle famiglie /LONG, /SHORT, /trend, /CANDELE e /frattale; /fake e /gap sono controlli complementari. /TOP resta cross-market, quindi non va interpretato come classifica esclusivamente USA. Non sommare due volte lo stesso ticker o la stessa evidenza.
2. **Trendline Daily:** costruire resistenza discendente per LONG e supporto ascendente per SHORT su swing reali. Calcolare distanza percentuale, lato della linea, età del cross e qualità dei punti.
3. **Regime Weekly/Daily:** usare Weekly e Daily Yahoo per evitare di trattare un rimbalzo contro trend come breakout strutturale. Un conflitto Weekly impedisce l'etichetta BREAKOUT CONFERMATO; Weekly non disponibile anche dopo il fallback Stooq viene mostrato come n/d, non inventato.
4. **Conferme intraday:** preferire 5m/15m/1h del ledger quando sufficienti; controllare direzione, EMA, volumi relativi, pattern candlestick, Ichimoku e Bollinger/Keltner.
5. **Mercato guida:** confrontare il benchmark USA pertinente (NQ per titoli Nasdaq più sensibili, ES per il resto). È contesto, non veto automatico.
6. **Classifica finale USA:** eseguire /trend USA sui titoli USA emersi dal pre-screen (o sull’intera watchlist_us) e ordinare per fase trendline e prossimità, poi conferme/score. /TOP e /trend USA sono due passaggi distinti: al momento i loro output non vengono fusi automaticamente. Lo score resta euristico, non è una probabilità di successo.

## 4. Priorità di ordinamento

1. Rottura confermata recente: cross entro 2 barre Daily, prezzo entro 2,5% dalla linea, Weekly non in conflitto e conferme Daily/intraday/volume presenti.
2. Pre-rottura molto vicina: distanza entro 1,25%, pressione 5m/15m coerente e almeno 2 feedback scanner. È una watchlist, non un breakout.
3. Rottura recente: cross entro 3 barre Daily e distanza entro 2,5%, con conferme parziali chiaramente elencate.
4. Altri breakout confermati più lontani/meno recenti.
5. Pre-rotture più ampie e setup in osservazione.

A parità di fase: score tecnico, distanza assoluta dalla trendline e recenza. La vicinanza alla linea non basta da sola: serve pressione coerente e il report deve distinguere PRE-ROTTURA, ROTTURA RECENTE — CONFERME PARZIALI e BREAKOUT CONFERMATO.

## 5. Comando

- /trend USA: solo universo azionario USA.
- /trend USA LONG: solo candidati LONG USA.
- /trend USA SHORT: solo candidati SHORT USA.
- /trend, /trend LONG, /trend SHORT: mantengono il comportamento cross-market preesistente.

Questa modalità restringe la ricerca tecnica all’universo azionario USA; non certifica l’esistenza di un certificato Fineco/ISIN PREMIUM né il collegamento KID → sottostante per ciascun titolo. Tale verifica resta documentale e separata.\n\nIl report deve mostrare: prezzo, livello trendline, distanza %, età del cross, Weekly/Daily, 15m/5m/1m, volume relativo, feedback scanner positivi/mancanti, benchmark e fonte effettiva dei dati intraday. 1m è solo timing.

## 6. Condizioni di sicurezza

- Non presentare una pre-rottura come breakout confermato.
- Nessun prezzo, volume, OHLC o timeframe inventato.
- Nessun fallback silenzioso: indicare Yahoo, ledger o Stooq EOD dove pertinente.
- I dati stale o incompleti non partecipano alla conferma.
- Non interpretare score 0–100 come probabilità statistica calibrata.
- Non eliminare, correggere o riscrivere il ledger e YEAR_ZERO; nuove osservazioni solo in append.
- Nessun ordine o esecuzione broker: è uno scanner informativo.

## 7. Stato operativo

La modalità /trend USA e la priorità per vicinanza/rottura trendline sono state aggiunte al codice. Il collector ora salva OHLCV completo per le nuove barre chiuse; il lettore ledger è database-first per 5m/15m/1h e usa Yahoo come fallback trasparente.

**Non dichiarare ancora maturo il database intraday:** le righe storiche esistenti sono close-only e il campione osservato era di circa 7 barre per ticker. Servono nuovi cicli del collector e test verdi per certificare la copertura 5m/15m/1h. Il timeframe 1m resta Yahoo-only.
