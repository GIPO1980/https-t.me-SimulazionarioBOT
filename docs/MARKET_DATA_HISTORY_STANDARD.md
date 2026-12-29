# Standard operativo — storico mercati, PREMIUM e scadenze

**Versione:** 1.2
**Data:** 30 novembre 2026
**Ambito:** tutti gli strumenti presenti nel catalogo SIMULazionario, non soltanto quelli PREMIUM.

## 1. Universo monitorato

Il catalogo data/equity_master.csv è la base dell'universo corrente: 161 righe, composte da 40 titoli FTSE MIB, 60 titoli FTSE Italia Mid Cap, 1 ulteriore titolo italiano PREMIUM (Iveco Group), 28 azioni USA, 16 azioni europee PREMIUM aggiuntive, 7 indici e 9 materie prime. SpaceX RG-A resta fuori dalla raccolta perché non ha un ISIN/ticker pubblico verificato.

I sette indici hanno il seguente personaggio di riferimento:

| Indice | Personaggio |
|---|---|
| FTSE MIB | GIPO |
| FTSE Italia Mid Cap | ErMao Vontry |
| S&P 500 | IVO |
| Dow Jones | Fernan Dalio |
| Nasdaq Composite | Stefan Inho |
| DAX 40 | Elena Aruttob |
| EURO STOXX 50 | George Colombo |

La lista dei 63 sottostanti PREMIUM concordati è conservata separatamente in data/premium_underlyings.csv. Non è consentito aggiungere nomi a tale lista senza approvazione. Al momento 62 righe hanno un ISIN sottostante: 18 sono documentate direttamente da schede prodotto Vorvel e 44 provengono dal catalogo interno e restano in attesa di riconciliazione sulle fonti autorizzate. Tutti i 62 titoli con ISIN sono collegati al collector tramite master_ticker. SpaceX RG-A resta senza ISIN pubblico verificato e non viene inventato.

Nel workbook sono distinti:
- **ISIN sottostante**: ISIN dell'azione presente nel catalogo, se disponibile;
- **ISIN certificato**: ISIN del prodotto negoziabile su Vorvel/Fineco/FIXLEV, valorizzabile soltanto dopo riconciliazione sulle fonti autorizzate.

Le righe PREMIUM sono evidenziate in giallo. L'ISIN sottostante e la relativa fonte sono esposti separatamente dall'ISIN del certificato. L'assenza di un ISIN non viene colmata per supposizione: SpaceX RG-A resta in stato NO_PUBLIC_ISIN_UNVERIFIED.

## 2. Regole di raccolta e granularità

1. Il collector conserva soltanto osservazioni realmente ricevute, con fonte, timestamp di mercato, timestamp di acquisizione, intervallo, OHLCV e stato qualità quando disponibili.
2. A ogni esecuzione il collector archivia tutte le barre 5m chiuse e non ancora registrate restituite da Yahoo, non soltanto l'ultima. Se il job parte dopo 30 minuti, recupera quindi le barre intermedie ancora presenti nella risposta 5m della fonte; la serie non dipende dal numero di esecuzioni.
3. Una barra 5m è valida solo se è chiusa e contiene OHLC reale coerente. Non si ricostruiscono Open/High/Low da un Close.
4. Se una fonte fornisce soltanto dati a 30m, la riga resta 30m. Non viene trasformata in sei barre 5m e non viene interpolata.
5. Il foglio Copertura calcola cadenza mediana, gap massimo e numero di intervalli oltre 10 minuti; una serie nominalmente 5m con gap superiori a 10 minuti viene segnalata GAP_5M_RILEVATO.
6. Le serie daily/EOD sono distinte da quelle intraday. Un close giornaliero può integrare il quadro storico giornaliero, ma non completa una serie intraday.
7. Stooq richiede una chiave API per la raccolta automatizzata: il collector legge il secret STOOQ_API_KEY da GitHub Actions (non da Render). La chiave gratuita si richiede su https://stooq.com/q/d/?s=spy.us&get_apikey e si salva in https://github.com/GIPO1980/simulazionario-bot/settings/secrets/actions/new con nome STOOQ_API_KEY. Il fallback Stooq attualmente abilitato è esplicitamente 1d per le materie prime; non viene spacciato per 5m. La copertura Stooq intraday per ogni singolo titolo/mercato deve essere verificata prima di abilitarla.
8. Nessun fallback silenzioso, prezzo sostitutivo, riempimento di buchi o conversione di un asset diverso.

## 3. Materie prime e scadenze

I quattro certificati commodity Fineco registrati sono:

| Sottostante | ISIN certificato | Future candidato (non approvato) |
|---|---|---|
| Natural Gas | IT0005732695 | NYMEX Henry Hub NG |
| Gold | IT0005732448 | COMEX Gold GC |
| Crude Oil | IT0005732505 | NYMEX WTI CL |
| Silver | IT0005732752 | COMEX Silver SI |

Il nome commerciale non dimostra da solo il mapping. Le schede Vorvel dei quattro ISIN identificano i contratti sottostanti e riportano le date di fine negoziazione dei certificati. I link PDF KID e condizioni definitive sono registrati nel file di configurazione; collection_enabled resta comunque false finché il testo KID non viene letto e confrontato con la data Vorvel, e finché non sono approvati i diritti d'uso.

Per ogni ISIN devono essere verificati e archiviati:
- KID ufficiale e relativa versione/hash;
- denominazione e identità esatta del sottostante;
- eventuale indice, metodologia e regola di rolling;
- exchange, simbolo del future, contratto/mese e regola di selezione;
- valuta, unità, moltiplicatore, calendario e fuso orario;
- **ultimo giorno di negoziazione del certificato indicato dal KID**, se esplicitamente riportato;
- eventuale **ultimo giorno di negoziazione del future sottostante**, da documentazione exchange separata;
- fonte, timestamp, diritti d'uso e approvazione per singolo ISIN.

Le due date non sono intercambiabili. Il sistema non deduce l'ultimo giorno di negoziazione dalla sola data di scadenza, dal nome del future o dal mese del contratto.

commodity_kid_audit.py esegue ogni giorno un controllo fail-closed. Legge soltanto l'URL PDF Fineco esplicitamente registrato in config/commodities_premium.yaml, verifica che la risposta sia un PDF, registra SHA-256 e cerca una data associata testualmente a “ultimo giorno di negoziazione” / “last trading day”. La data estratta dal KID deve coincidere con quella riportata nella scheda prodotto Vorvel. Se il PDF manca, non è accessibile, non contiene una data esplicita o presenta una data discordante, il risultato resta bloccato. L'audit non abilita mai da solo la raccolta prezzi.

**Stato attuale:** per i quattro ISIN sono registrati i link PDF KID/condizioni definitive, i codici dei futures identificati nelle schede Vorvel e le date di fine negoziazione dei certificati. La verifica del testo dei KID e il confronto automatico con le date Vorvel sono ancora pendenti; la raccolta PREMIUM resta bloccata. La data del certificato non va confusa con l'ultimo giorno di negoziazione del future.

## 4. Workbook Excel giornaliero

market_history_workbook.py genera reports/simulazionario_storico_mercati.xlsx con:
- Catalogo: universo monitorato, ISIN sottostante, mercato, personaggio indice, fonte/intervallo dell'ultima osservazione;
- Premium: i 63 sottostanti concordati, in giallo, con ISIN sottostante distinto dall'ISIN del certificato;
- Scadenze_KID: ISIN commodity, stato del KID, data di fine negoziazione del certificato, data estratta dal KID, data Vorvel, contratto future identificato e collegamenti documentali;
- Storico: storico normalizzato con fonte, intervallo e timestamp;
- Copertura: frequenza e copertura effettiva per titolo/fonte;
- Indice_giorni e un foglio G_YYYYMMDD per ogni giorno presente nello storico.

Il workbook viene ricostruito dagli archivi append-only: le nuove giornate aggiungono un nuovo foglio, senza cancellare i fogli precedenti. Il file viene pubblicato come artifact GitHub Actions con retention di 90 giorni; non viene salvato sul filesystem effimero di Render.

## 5. Pianificazione

- **Intraday:** il workflow equity-price-collector.yml continua a tentare la raccolta ogni 5 minuti nei giorni feriali e conserva soltanto nuove barre chiuse valide.
- **Fine giornata:** daily-market-archive.yml acquisisce il contesto, esegue l'audit KID, rigenera il workbook e pubblica gli artifact.
- **Render:** il servizio Free non è un archivio persistente e può sospendersi. Il lettore dello storico USA usa EQUITY_US_HISTORY_TOKEN (fine-grained GitHub token con Contents: Read) per leggere la cache dal repository privato. I commit sotto data/** non devono provocare un redeploy del webhook.

## 6. Criteri di completamento

Il processo è considerato operativo soltanto quando:
- test automatici verdi;
- collector append-only e senza duplicati/corruzioni;
- workbook generato e scaricabile;
- fonti e intervalli visibili per ogni riga;
- KID e date di negoziazione verificati per singolo ISIN;
- mapping e diritti d'uso documentati;
- nessuna riga bloccata mostrata come dato PREMIUM valido.


## 7. Politica storicità PREMIUM

Il requisito vincolante per la storicità completa e la copertura verificabile di ogni sottostante PREMIUM è definito in [docs/PREMIUM_HISTORICAL_COVERAGE_POLICY.md](PREMIUM_HISTORICAL_COVERAGE_POLICY.md). La matrice dei provider gratuiti, dei ritardi e dei timeframe è in [docs/FREE_HISTORICAL_DATA_SOURCE_MATRIX.md](FREE_HISTORICAL_DATA_SOURCE_MATRIX.md). Le direttive sono: solo fonti gratuite, accettazione di dati ritardati anche di giorni, recupero della massima profondità realmente disponibile, priorità ai 63 sottostanti PREMIUM e nessuna modifica automatica del perimetro. La presenza di una fonte nella matrice non ne autorizza l'attivazione finché non sono verificati copertura, termini e diritti d'uso.
