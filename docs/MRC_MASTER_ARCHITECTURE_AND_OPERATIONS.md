# MRC — Master architecture, operations and acceptance register

**Documento canonico MRC · versione 1.5 · aggiornato 2026-12-08**
**Repository:** `GIPO1980/simulazionario-bot` · **ramo di riferimento:** `main`
**Riferimento storico:** [PR #59 — Integrate 167-title Master and MRC/TOP shadow](https://github.com/GIPO1980/simulazionario-bot/pull/59)
**Commit di merge PR #59:** `82873f992dbfe011ecd15bb6f10d32296f6b645f`
**Baseline main aggiornata:** master v1.4 al commit `53847050099da0c560501ce605e9a1c6131d0ae2`; schema MRC_KNOWLEDGE v0.3 al commit `00c2ba8e3df004a363462357115dfad2832c38e4`.

> Questo documento è la fonte unica dei requisiti, delle decisioni, dei gate, dei test e dello stato di avanzamento MRC. Ogni modifica a codice, dati, workflow o configurazione MRC deve essere confrontata con questa specifica e registrata qui nello stesso cambiamento. In caso di conflitto prevalgono le regole di integrità degli archivi, la sicurezza e le decisioni esplicite dell'utente.

## 0. Stato generale e regole di governo

### 0.1 Stato verificato al 2026-12-08

| Area | Stato | Evidenza / limite |
|---|---|---|
| PR #59 | MERGED | Merge commit indicato sopra; CI verde sulla PR non prova l'integrazione runtime di tutte le fonti |
| Master strumenti/listing identity | PRESENTE | PR #59 ha portato il Master a 167 strumenti e introdotto `instrument_identity.py` / `listing_venues.csv` |
| MRC shadow in TOP | PRESENTE, LIMITATO | `top_scanner.py` invoca `mrc_top.reconcile(merged, limit=10)`; il callsite non passa reader Daily/FRATTAB, loader storico, lineage o persistenza |
| `mrc_top.py` | PRESENTE | Supporta callback opzionali per storico e lineage, ma la loro presenza non prova che siano collegati o utilizzati dal callsite TOP |
| Gate qualità provider | DISPONIBILE SU PR #53, NON SU MAIN | PR #53 è ancora aperta in Draft; i file `mrc_data_quality.py` e `mrc_benchmark.py` sono sulla sua branch, non risultano nel `main` controllato |
| Benchmark paired | DISPONIBILE SU PR #53, NON SU MAIN | 17 test dichiarati superati sul commit storico della branch; non è evidenza di benchmark reale |
| Daily / FRATTAB M5 | INVENTARIO STRUTTURALE PARZIALE | Trovati FRATTAB/M5 e ZIP Daily su MEGA; schemi interni, copertura e reader non ancora qualificati; sorgenti intatti |
| Internet intraday odierno | DA PROGETTARE/QUALIFICARE | Non è dimostrata una fonte gratuita, legale, affidabile e OHLCV 1m per ogni listing |
| PRR eventi | DA INTEGRARE/QUALIFICARE | Necessari calendario, provenienza, timestamp di pubblicazione e valid-time/known-time |
| Benchmark RAM/CPU/I/O/rete | NON ANCORA MISURATO | Non fissare limiti numerici senza misure sul dispositivo Termux reale |
| Ingestione report Termux | DA RENDERE AFFIDABILE | Gli script devono stampare il rapporto prima di chiudere stdout e preferire allegato/trasferimento automatico; ChatGPT non accede autonomamente al filesystem Android |

Gli stati descrivono ciò che è stato verificato, non una previsione. Aggiornarli solo con evidenza riproducibile, commit/test/log e data.

### 0.2 Regole inderogabili

1. **Divieto assoluto di cancellazione dei dati già acquisiti:** nessuna riga, barra, file, partizione, snapshot o versione storica già acquisita può essere eliminata. I dataset esistenti possono essere letti e utilizzati; la loro estensione avviene in modalità append-only, aggiungendo nuove osservazioni/partizioni/versioni senza sovrascrivere quelle precedenti. Le trasformazioni e normalizzazioni producono viste derivate separate, mai sostituzioni degli originali.
2. **Append-only:** nuove osservazioni e correzioni sono nuove righe/versioni. Mai correggere una riga storica in-place.
3. **MEGA è lo storage di riferimento per le basi dati precompilate:** MRC deve poter leggere e utilizzare i dataset già presenti su MEGA. Le nuove acquisizioni/estensioni vanno aggiunte in append-only, preferibilmente come nuove partizioni o file/versioni con manifest e hash, senza cancellare o sovrascrivere dati già acquisiti. Upload e trasferimenti append-only fanno parte del flusso previsto e non sono vietati in via generale. Evitare soltanto che un database transazionale vivo con journal/lock venga usato direttamente dentro una cartella sincronizzata: eventuale cache/DB di lavoro locale deve restare riconciliabile con la base precompilata MEGA.
4. **No duplicate collector:** FRATTAB raccoglie M5; MRC legge/consuma. Non creare un secondo collector per lo stesso flusso.
5. **No invented data:** missing non significa zero; niente OHLC sintetico, interpolazione, timestamp dedotti, valuta convertita o fonte attribuita impropriamente.
6. **No paid dependencies:** non attivare provider, licenze, API, servizi, crediti o piani a pagamento. Verificare sempre termini e diritti d'uso prima di usare/redistribuire dati.
7. **No production side effects:** nessun ordine, modifica di segnali, ranking TOP, Telegram, registry o deploy Render nelle fasi TEST/SHADOW.
8. **No overclaim:** codice presente, CI verde o dato visualizzato non dimostrano copertura, qualità, valore predittivo o risparmio di risorse.
9. **Main:** l'utente ha autorizzato l'implementazione su `main` per questa iniziativa. Ogni scrittura deve essere limitata, atomica, verificata e tracciata; non fare force-push né riscrivere commit. Non modificare altri componenti non necessari.
10. **PR #59 è un riferimento storico e già merged:** la sua implementazione e il perimetro originario descrivono ciò che fu consegnato allora, non impongono limiti all'architettura attuale. Le nuove disposizioni di questo documento superano eventuali esclusioni o rigidità precedenti: MRC è autorizzato a leggere le basi precompilate su MEGA e a estenderle in append-only, con divieto di cancellazione dei dati acquisiti.

## 1. Principio architetturale

**Daily costruisce la conoscenza di fondo; M5 descrive il comportamento intraday; Internet aggiorna la conoscenza con ciò che sta accadendo oggi; PRR fornisce il contesto degli eventi. MRC misura quanto ogni componente aggiunge realmente.**

MRC è il motore centrale di conoscenza/statistiche, non un bot indipendente e non un duplicato di FRATTAB.

- **FRATTAB** acquisisce e conserva le osservazioni secondo le proprie regole e checkpoint.
- **MRC** legge le fonti qualificate, le allinea nel tempo, costruisce statistiche, valuta ipotesi e benchmark, registra provenienza e qualità e restituisce contesto consultabile.
- **TOP/scanner** possono eventualmente consumare output MRC soltanto dopo gate, benchmark, test di regressione e promozione esplicita.
- **PRR** arricchisce gli eventi, ma non sostituisce la ricerca Internet MRC né i prezzi di mercato.

Flusso logico previsto:

```text
Daily immutabile ─┐
FRATTAB M5 ───────┤
Internet oggi ───┼──> MRC: identity + quality + time alignment
PRR eventi ──────┘          │
                            ├──> knowledge/features versionati
                            ├──> benchmark paired / walk-forward
                            ├──> report qualità, copertura e risorse
                            └──> output SHADOW (inizialmente)
```

Le fonti restano distinte: MRC può produrre viste derivate, non fondere o riscrivere gli archivi sorgente.

## 2. Contratto delle fonti

### 2.1 Daily — conoscenza statistica di fondo

Uso previsto: distribuzioni storiche, trend, volatilità, gap, range, stagionalità, frattali/analogie, frequenze condizionate, livelli e probabilità empiriche con denominatori espliciti.

- Leggere l'archivio esistente in sola lettura.
- Conservare separatamente dati originali e viste derivate.
- Non ricostruire retroattivamente componenti storici di indici che non appartenevano all'indice nel passato.
- Non assumere copertura uniforme: produrre inventario per ticker, ISIN/listing, timeframe, intervallo date, righe, gap e fonte.
- L'obiettivo storico generale è dal 2015-01-01 (o dalla prima osservazione realmente disponibile); non inventare la parte mancante.

### 2.2 FRATTAB M5 — comportamento intraday

Uso previsto: sequenze, accelerazioni/rallentamenti, volumi, rotture e falsi breakout, gap closure, recuperi, ritracciamenti, test di supporti/resistenze, fasce orarie e sviluppo intraday di strutture Daily.

- La fonte è la tabella/archivio M5 FRATTAB già acquisita; MRC non deve duplicare la raccolta.
- Percorso MEGA già indicato dall'utente: `mega:DATA/FRATTAB/M5/`; esistenza, struttura e copertura attuali vanno riconfermate in audit read-only.
- Non presumere che tutti i file siano già normalizzati in una tabella omogenea.
- Auditare separatamente JSONL, JSONL.GZ e altri formati; riconoscere `timestamp_utc` e gli alias effettivamente presenti.
- Verificare mapping ticker, ISIN, MIC/listing e corporate actions senza concatenare serie diverse.
- Normalizzazione, parsing e aggregazioni solo in staging/derived, con input hash, versione parser e output hash.
- Daily e M5 restano archivi separati e intatti.

### 2.3 Internet — osservazioni odierne e intraday

Per ciascun titolo MRC ricerca la migliore fonte gratuita e legalmente utilizzabile disponibile per il mercato e il timeframe richiesti.

Priorità:
1. Titoli italiani: Borsa Italiana/Euronext come fonte primaria da qualificare.
2. Altri mercati: fonte primaria gratuita effettivamente disponibile, con venue e licenza verificate.
3. Fallback soltanto se la fonte primaria manca o presenta un gap documentato; la seconda fonte è un'osservazione distinta, non una sostituzione silenziosa.

Per ogni fonte registrare:
- ticker, ISIN/identificativo, emittente, classe, listing, MIC e valuta;
- provider reale, URL/endpoint o riferimento fonte, condizioni/diritti d'uso verificati;
- timeframe nativo, tipo barra, OHLCV, stato barra chiusa, eventuali adjustment/pre-post;
- timestamp della barra, timezone, timestamp acquisizione, ritardo calcolato;
- copertura, gap, duplicati, qualità, motivo di esclusione e versione parser.

**1 minuto è il timeframe obiettivo per i titoli italiani, non una garanzia di disponibilità.** Se il dato 1m OHLCV non è realmente disponibile, usare il timeframe più basso verificato e dichiararlo. Un grafico/quotazione ritardata di 15 minuti non diventa real-time perché aggiornato ogni minuto. Il dato intraday gratuito mostrato dal sito Borsa Italiana può essere ritardato; separare sempre il dato del sito dai servizi ufficiali real-time e dai relativi diritti/licenze.

I timeframe 1m/5m sono contesto e timing. Non generano autonomamente segnali operativi se le regole del bot richiedono conferme da timeframe chiusi >=15m.

### 2.4 PRR — contesto eventi

PRR deve fornire eventi strutturati, almeno:
- calendari macroeconomici e banche centrali;
- trimestrali, guidance e comunicati societari;
- dividendi, assemblee, corporate actions;
- scadenze, catalizzatori e date societarie rilevanti.

Ogni evento deve distinguere:
- `event_time` / valid time: quando l'evento accade o produce effetto;
- `published_at` / known time: quando l'informazione è diventata conoscibile;
- timezone, fonte, URL/riferimento, raccolta, revisione e affidabilità;
- evento previsto, confermato, rinviato, annullato o consuntivato.

Per il backtest conta solo ciò che era noto al timestamp decisionale. Un evento pubblicato dopo non può contaminare il passato.

## 3. Identità e allineamento temporale

- La chiave primaria della serie è l'identità dello specifico strumento/listing: ISIN o identificativo ufficiale, MIC, classe e ticker/versione.
- Ticker uguali su listing diversi, ADR, azione ordinaria, warrant e strumenti derivati non vanno accorpati.
- Un emittente con più listing può avere una relazione societaria, ma ogni serie prezzi resta separata.
- Valute originali preservate; nessuna conversione automatica.
- Corporate actions e cambi ticker sono mapping versionati con validità temporale; non rinominare retroattivamente le osservazioni.
- Timestamp sempre timezone-aware; conservare timestamp sorgente e normalizzato UTC.
- Allineare sessioni, calendari, festività, aste, after-hours e fusi; non unire after-hours a regular session senza flag.
- Barre derivate (es. 15m da 3 barre 5m) devono essere etichettate come derivate, con formula e input; non presentarle come native.
- Nessun look-ahead: al tempo decisionale T si può utilizzare solo informazione con `known_at <= T` e barra effettivamente chiusa.

## 4. Qualità e ammissione dati

La base di PR #53 è da riutilizzare selettivamente, dopo audit e test sul codice attuale; non duplicarla né fare merge cieco della branch.

Stati canonici:
- `FRESH`: identità/provenienza valide, timestamp coerenti, barra chiusa e qualità sufficiente.
- `STALE`: dato presente ma oltre la soglia del timeframe/sessione.
- `PARTIAL`: informazione incompleta (ad esempio volume assente) che non può sostenere metriche dipendenti dal campo mancante.
- `UNAVAILABLE`: fonte o osservazione non disponibile.
- `INVALID`: identità, timestamp, OHLCV o sequenza non validi.

Gate minimi:
1. Identità, venue/MIC, classe, valuta e mapping verificati.
2. Fonte e diritti d'uso documentati.
3. Timestamp timezone-aware; source timestamp non successivo alla cattura; nessun timestamp futuro.
4. Barra chiusa; OHLC coerenti; prezzi positivi; volume non negativo; duplicati e ordine cronologico verificati.
5. Freschezza calcolata secondo timeframe e sessione, con soglie configurate e motivate.
6. Nessun fallback silenzioso e nessun dato mancante convertito in zero.
7. Esclusioni e motivazioni conservate nel report.

La qualità è specifica per uso: una riga può essere utile per metadata audit ma non idonea per benchmark OHLCV. Il record PRY.MI Yahoo riportato nella PR #53 (snapshot prezzo, ritardo circa 17m38s, senza OHLCV completo) è prova di metadata/provider, non un campione valido per benchmark intraday o weekly.

## 5. Benchmark incrementale — prova del valore aggiunto

Confronti paired sugli stessi strumenti, timestamp decisionali, disponibilità e orizzonti; outcome conteggiati soltanto quando maturati.

| Variante | Componenti incluse | Scopo |
|---|---|---|
| B0 — BASELINE | Daily | riferimento statistico |
| B1 | Daily + M5 | valore aggiunto del comportamento intraday |
| B2 | Daily + M5 + Internet oggi | valore aggiunto delle condizioni odierne |
| B3 | Daily + M5 + Internet + PRR | valore aggiunto del contesto eventi |

Metriche minime:
- campioni comuni, copertura, denominatori e tasso dati esclusi per qualità;
- conferme obiettive, precisione, falsi positivi, falsi negativi (con metodo del campione di revisione);
- conflitti, duplicati/famiglie fonte correlate, ambiguità e casi irrisolti;
- target, invalidazione, MFE, MAE, tempo al target e anticipo utile;
- risultati separati per timeframe, mercato, settore, regime e sessione;
- intervalli di confidenza quando il campione lo consente;
- tempo CPU/wall-clock, memoria, I/O, spazio e traffico per variante.

Regole statistiche:
- split cronologici walk-forward e out-of-sample; nessun random split che mescoli il futuro.
- Intraday e weekly separati; non aggregare orizzonti diversi in un solo tasso.
- Stessi sample ID e timestamp per ogni variante paired.
- Outcome non maturati restano `OPEN/UNMATURED`, non falsi positivi né successi.
- Non dichiarare miglioramento senza baseline, numeratore, denominatore, numerosità e intervallo temporale.
- Non accettare miglioramento apparente ottenuto riducendo i segnali quasi a zero: misurare copertura e recall insieme a precisione.
- Confrontare anche il costo marginale di ogni componente.
- Se il campione è insufficiente: `NOT_ENOUGH_EVIDENCE`, mai successo o zero prestazioni.

## 6. Maturità e modalità di esecuzione

Maturità statistica per ogni strumento/timeframe/modello:
- `NON_DISPONIBILE`: dati o copertura non idonei.
- `PROVVISORIA`: osservazioni reali qualificate ma campione/outcome ancora insufficienti.
- `VALIDATA`: gate, benchmark out-of-sample, stabilità e copertura superati secondo criteri documentati.

Ogni scheda mostra numero osservazioni, periodo, ultima elaborazione, fonti, qualità, versione algoritmo e intervallo di confidenza.

Modalità:
1. **TEST:** fixture sintetiche segregate; non contaminano archivi, statistiche o benchmark reali.
2. **SHADOW:** dati reali qualificati, output diagnostico isolato; nessun effetto su segnali, ranking, comandi o produzione.
3. **OPERATIVA:** solo dopo benchmark, regressioni, verifica risorse e approvazione esplicita dell'utente.

L'autonomia MRC può regolare priorità/sensibilità entro limiti versionati. Modifiche strutturali ad algoritmi, timeframe, regole, soglie o segnali richiedono test e approvazione. Ogni variazione conserva valore precedente, nuovo valore, motivazione, commit e risultati.

## 7. RAM, CPU, tempi, I/O e rete

La misurazione è requisito di progetto fin dall'inizio.

Misurare separatamente e cumulativamente:
- processo idle e baseline;
- lettura Daily;
- lettura/parsing M5 (inclusi gzip);
- raccolta/lettura Internet;
- parsing e join PRR;
- normalizzazione, feature engineering e benchmark;
- MRC isolato e MRC insieme a TOP;
- memoria incrementale per fonte, picco e memoria dopo rilascio degli oggetti.

Strumenti preferiti, senza dipendenze inutili:
- `/proc/self/status` (`VmRSS`, `VmHWM`) e `/proc/meminfo` su Linux/Termux;
- `resource` quando disponibile;
- `tracemalloc` per heap Python, dichiarando che non include necessariamente tutta la memoria nativa;
- `psutil` soltanto se già presente e senza renderlo dipendenza obbligatoria.

Misurare inoltre CPU time, wall-clock, bytes letti/scritti, file aperti, spazio staging/output, richieste HTTP, bytes ricevuti/inviati e cache hit/miss.

Vincoli:
- Benchmark pesanti sul dispositivo Termux reale o ambiente gratuito già disponibile, non sul Render Free.
- Non dedurre RAM del telefono dai limiti Render.
- Elaborazione a blocchi/streaming, letture selettive, caching limitato, rilascio esplicito di DataFrame/array e nessun caricamento dell'intero archivio/catalogo se non necessario.
- Non introdurre nuovi servizi/worker/dischi a pagamento.
- Definire soglie massime di RAM/CPU/tempo solo dopo una baseline reale misurata sul dispositivo. Prima si raccolgono dati, poi si fissano limiti motivati.
- Ogni benchmark riporta ambiente, versione Python, sistema, commit, dipendenze e condizioni di esecuzione.

## 8. Storage, checkpoint e ripresa

- Staging locale separato dagli archivi originali; output derivati in directory/versione dedicate.
- Checkpoint persistenti e ripresa idempotente dopo chiusura Termux, crash o interruzione.
- Ogni unità di lavoro ha input fingerprint/hash, stato, cursore, contatori e output hash.
- Una seconda esecuzione sugli stessi input deve produrre zero duplicati e nessuna modifica alle righe già acquisite.
- Le basi dati precompilate persistenti risiedono su MEGA e sono una fonte primaria di lettura per MRC; non duplicare inutilmente interi archivi sul dispositivo.
- MRC può leggere da MEGA e produrre estensioni append-only: nuove partizioni/file/versioni e manifest aggiornati, preservando byte e hash degli oggetti/righe preesistenti.
- L'audit iniziale read-only serve a inventariare e verificare lo stato prima dell'integrazione; non costituisce un divieto permanente di scrittura. Dopo la verifica, le scritture append-only sono ammesse secondo il flusso previsto.
- Evitare database transazionali vivi (journal/lock) direttamente in cartelle sincronizzate; se necessario, usare un DB/cache locale temporaneo e sincronizzare snapshot o delta append-only verso MEGA.
- Ogni estensione deve essere riprendibile, idempotente e verificata con manifest, dimensioni, hash e controllo che i dati precedenti siano rimasti invariati.
- Non stampare token, API key, contenuti di configurazione o percorsi che espongano segreti.
- Chiavi API già presenti restano nel loro percorso sicuro; non inserirle nel repository, nei report o nella chat.

## 9. Report Termux e gestione errori

### 9.1 Limite tecnico da non nascondere

ChatGPT non può aprire autonomamente il terminale Android, leggere in background il filesystem Termux, osservare comandi in esecuzione o ricevere file da un dispositivo senza un canale di trasferimento esplicito. Non esiste un accesso persistente invisibile al telefono.

Il flusso pratico deve quindi automatizzare la preparazione e il trasferimento del report, non fingere un accesso diretto:
1. lo script Termux esegue audit/test e cattura stdout/stderr e codici di uscita;
2. genera un report TXT/JSON sanitizzato, con timestamp Europe/Rome e UTC, commit, ambiente, comandi, esiti e traceback;
3. mantiene i file temporanei durante la diagnosi;
4. rende il report disponibile tramite clipboard Android (`termux-clipboard-set`) oppure condivisione/allegato;
5. l'utente incolla/condivide il contenuto nella conversazione; da quel momento l'assistente può leggerlo, classificare gli errori, confrontarli con questa specifica e preparare una correzione completa;
6. i temporanei si cancellano soltanto al termine, con comando esplicito e dopo conferma dell'esito.

La clipboard richiede che il contenuto venga incollato nella chat; la condivisione Android richiede che l'utente scelga la destinazione. Non promettere invio automatico diretto a ChatGPT da Termux.

### 9.2 Schema minimo del report

Ogni report deve includere:
- `report_id`, data/ora UTC e Europe/Rome, dispositivo/OS, versione Python;
- repository, branch, commit SHA, stato working tree;
- comando/test eseguito e relativo exit code;
- file/percorsi controllati, dimensioni e hash ove applicabile;
- dipendenze e versioni effettivamente presenti;
- risultati per test, conteggi, durata e risorse;
- errori completi e traceback, senza segreti;
- file temporanei creati e loro stato di conservazione;
- riepilogo PASS/FAIL/BLOCKED/NOT_RUN.

Sanitizzare token, API key, cookie, URL firmati, credenziali, variabili d'ambiente sensibili e dati personali prima del trasferimento. Non inviare il contenuto grezzo di `.env`, configurazioni segrete o log con credenziali.

### 9.3 Gestione degli errori

Ogni errore viene registrato in un issue ledger con: ID, data, componente, commit, riproducibilità, severità, evidenza, causa confermata/ipotesi, requisito violato, correzione proposta, test di regressione, stato e commit di chiusura.

Non correggere sulla base di un frammento isolato se serve il traceback o il contesto. Non chiedere all'utente di modificare righe di codice: fornire un blocco completo Termux verificato, con controlli preventivi, backup/staging, idempotenza e report automatico.

## 10. Fasi di lavoro e gate di accettazione

| Fase | Attività | Gate per passare |
|---|---|---|
| P0 — Baseline | audit read-only repo, PR #59, PR #53, archivi locali/MEGA e risorse | inventario, hash, percorsi e limiti documentati; nessuna scrittura sorgente |
| P1 — Contratti | identity, qualità, timestamp, manifest, schema report | test deterministici; missing/stale/partial/invalid distinti |
| P2 — Daily | reader selettivo read-only e feature derivate | hash sorgenti invariati; copertura per ticker/timeframe; memoria misurata |
| P3 — M5 | reader FRATTAB M5, parsing JSONL/GZ, mapping e sessioni | nessun collector duplicato; idempotenza; checkpoint; confronto hash |
| P4 — Daily + M5 | feature e baseline paired | stessi campioni e timestamp; no leakage; contributo misurabile |
| P5 — Internet | ricerca odierna per titolo e timeframe più basso realmente disponibile | provider/diritti/freschezza/ritardo qualificati; fallback tracciati |
| P6 — PRR | eventi con valid-time e known-time | backtest point-in-time; eventi tardivi esclusi dal passato |
| P7 — Benchmark completo | B0/B1/B2/B3, walk-forward e out-of-sample | metriche paired, outcome maturati, copertura, stabilità e costi |
| P8 — Risorse | benchmark su Termux e MRC+TOP | RAM/CPU/tempo/I/O/rete misurati; limiti motivati |
| P9 — SHADOW | integrazione read-only e report MRC | regressioni zero; nessuna modifica ai risultati operativi |
| P10 — Promozione | valutazione finale | approvazione esplicita dell'utente prima di modalità OPERATIVA/deploy |

Nessuna fase si considera superata per il solo fatto che lo script termini senza eccezioni.

### Criteri di accettazione trasversali

- test unitari, integrazione, regressione e test di ripresa;
- input/output hash, immutabilità archivi e zero duplicati;
- idempotenza: seconda esecuzione senza nuovi input non produce nuove righe;
- qualità e provenienza complete per ogni osservazione ammessa;
- paired benchmark senza look-ahead e con outcome maturati;
- copertura e denominatori visibili, nessuna statistica senza campione;
- misure RAM/CPU/tempo/I/O/rete e confronto con baseline;
- report Termux completo, sanitizzato e trasferibile in chat;
- nessuna regressione su bot, scanner, TOP, Telegram, grafici o comandi esistenti;
- nessun costo/provider/servizio aggiunto;
- nessun deploy o attivazione operativa senza gate e approvazione.

## 11. Registro attività aperte

| ID | Attività | Stato iniziale | Evidenza necessaria / prossimo controllo |
|---|---|---|---|
| MRC-001 | Riconciliare PR #53 con main corrente e riutilizzare validator/benchmark senza merge cieco | OPEN | diff rispetto a main, audit test, controlli qualità e licenze |
| MRC-002 | Aggiungere/integrare test CI MRC nel flusso corrente | OPEN | workflow attivo su main, copertura test, esito commit esatto |
| MRC-003 | Audit read-only archivio Daily e layout MEGA | OPEN | manifest, hash, schema, date, copertura e prefissi immutati |
| MRC-004 | Audit read-only FRATTAB M5, inclusi JSONL.GZ e timestamp_utc | OPEN | file inventory, parsing, mapping ISIN/MIC, gap, hash |
| MRC-005 | Implementare reader MRC Daily/M5 selettivi e streaming | BLOCKED_BY_P0 | specifica reale dei file e test fixture |
| MRC-006 | Qualificare Internet 1m OHLCV Borsa Italiana/Euronext e alternative gratuite | OPEN | disponibilità effettiva, ritardo, termini, licenza, completezza |
| MRC-007 | Integrare PRR con valid-time/known-time | OPEN | schema eventi e fonti versionate |
| MRC-008 | Benchmark paired B0/B1/B2/B3 con walk-forward | BLOCKED_BY_DATA | dataset reali idonei e outcome maturati |
| MRC-009 | Misurare RAM/CPU/tempo/I/O/rete su Termux | OPEN | baseline device reale e report riproducibile |
| MRC-010 | Collegare MRC in modalità SHADOW alle fonti qualificate | BLOCKED_BY_P2_P8 | interfacce stabili, benchmark e regressioni |
| MRC-011 | Standardizzare report Termux e trasferimento clipboard/share | OPEN | script completo, sanitizzazione, exit code e prova di trasferimento |
| MRC-012 | Definire soglie risorse e criteri maturità VALIDATA | BLOCKED_BY_MRC-009 | misure reali e numerosità/outcome sufficienti |\n| MRC-013 | Definire e validare la nuova base MRC_KNOWLEDGE su MEGA, inclusi dati parziali, lacune e conflitti | SPEC_READY / ACCESS_PENDING | audit MEGA, percorso reale, formati, prova streaming e verifica hash remoto |

Aggiornare la tabella con stato, commit, data e riferimento al report. Non marcare DONE senza evidenza.

## 12. Relazione con PR #59, PR #53 e codice esistente

### PR #59 — baseline storico

PR #59 ha integrato Master a 167 strumenti, listing identity e MRC/TOP shadow leggero. Il suo callsite TOP invoca MRC dopo la raccolta/merge dei candidati, ma non passa loader storico, reader Daily/FRATTAB, reader lineage o persistenza. La descrizione originale delimitava il lavoro consegnato da PR #59 ed escludeva allora Daily/FRATTAB, reader/builder storico, benchmark dello storico e trasferimenti MEGA. Questa è una ricostruzione storica del perimetro di quella PR, **non un vincolo architetturale attuale**. Le disposizioni aggiornate autorizzano espressamente MRC a leggere le basi dati precompilate su MEGA e a estenderle in append-only. L'unico divieto assoluto sui dati è cancellare dati già acquisiti; non si deve quindi usare il perimetro storico di PR #59 per bloccare lettura, integrazione o crescita controllata degli archivi.

### PR #53 — riuso selettivo

PR #53 è stata verificata come Draft aperta su branch `mrc/provider-benchmark-validation-20261203`, head storico `09e8de856e70b291b7b801f19a8c8860558463bd`. Contiene:
- `mrc_data_quality.py` e test;
- `mrc_benchmark.py` e test;
- `docs/MRC_PROVIDER_AND_BENCHMARK_PROTOCOL.md`;
- `docs/MRC_REAL_SAMPLE_AUDIT.md`;
- workflow CI MRC.

I 17 test dichiarati superati sono riferiti al commit storico della branch, non al main attuale. I file non erano presenti in main al controllo del 2026-12-08. Prima di portare il codice: confrontare con main corrente, esaminare edge case, correggere eventuali difetti, ampliare test e verificare compatibilità Python/dipendenze. Non fare merge cieco della PR.

### TOP e MRC_TOP

Il file `mrc_top.py` su main supporta loader storico e lineage reader opzionali con limiti di query e riduzione dei DataFrame a metadati. Tuttavia il callsite in `top_scanner.py` usa solo `mrc_reconcile(merged, limit=10)`. La presenza delle callback non significa che siano collegate. Mantenere il comportamento TOP invariato finché non esistono benchmark e test specifici.

## 13. Registro modifiche al documento

| Versione | Data | Modifica |
|---|---|---|
| 1.0 | 2026-12-08 | Prima specifica canonica: architettura Daily/M5/Internet/PRR, benchmark progressivo, qualità, RAM, storage, report Termux, gate e attività aperte |
| 1.1 | 2026-12-08 | Chiarito che MEGA ospita le basi dati precompilate e che lettura/estensione append-only sono consentite; unico divieto assoluto: cancellare dati già acquisiti. Le esclusioni originarie di PR #59 sono solo storiche e non limitano la nuova architettura |\n| 1.2 | 2026-12-08 | Definita la specifica MRC_KNOWLEDGE su MEGA per consolidare osservazioni, feature, eventi, lacune e conflitti anche con fonti parziali; aggiunti criteri di lineage, maturità e idempotenza |

**Regola di manutenzione:** ogni PR/commit MRC deve aggiornare questo documento con requisiti toccati, stato prima/dopo, file modificati, test eseguiti/non eseguiti, risorse misurate, rischi residui e attività aperte. Se una modifica contraddice la specifica, fermarsi e registrare il conflitto prima di procedere.


## 14. Nuova base MRC_KNOWLEDGE su MEGA — consolidamento progressivo

La specifica tecnica dedicata è in [docs/MRC_KNOWLEDGE_MEGA_SCHEMA.md](MRC_KNOWLEDGE_MEGA_SCHEMA.md). La directory fisica `mega:DATA/MRC/KNOWLEDGE/` è stata creata e verificata via rclone l'08-12-2026; il listing era vuoto. Nessun part o manifest MRC è stato pubblicato e nessun dato sorgente è stato modificato.

### 14.1 Principio

MRC deve poter consolidare progressivamente la conoscenza anche quando Daily, FRATTAB, Internet o PRR sono parziali o temporaneamente indisponibili. La mancanza di una fonte non blocca le altre. Ogni calcolo è ammesso solo se i campi disponibili sono sufficienti per quello specifico uso; il sistema espone copertura, denominatore, limiti e maturità. Nessun dato mancante viene convertito in zero o inventato.

### 14.2 Contenuti distinti

La base MRC_KNOWLEDGE organizza record tipizzati: OBSERVATION, FEATURE, EVENT, GAP, CONFLICT e DECISION. Ogni risultato derivato conserva input record IDs/hash, parser o algoritmo/versione, valid_time, known_at, ingested_at, qualità, completezza e limitazioni. Gli archivi sorgente restano separati e intatti; la base MRC conserva riferimenti/derivazioni e non li sostituisce.

### 14.3 Gestione parzialità e conflitti

- OHLC senza volume può alimentare solo calcoli che non richiedono volume.
- Snapshot prezzo senza OHLCV non è un campione benchmark intraday OHLCV.
- Daily disponibile e M5 assente consente B0, ma non autorizza a inventare B1.
- Eventi senza published_at affidabile non entrano in backtest point-in-time.
- Fonti discordanti sono conservate entrambe; nessuna media o sostituzione silenziosa.
- Lacune e conflitti sono record espliciti e possono essere risolti solo aggiungendo nuove decisioni versionate.

### 14.4 Storage e pubblicazione

Layout iniziale proposto: part JSONL.GZ immutabili per data/tipo/run, manifest versionati, cataloghi identità/feature e report audit. Ogni run scrive nuovi part; verifica SHA-256 e conteggio prima di pubblicare il nuovo manifest. Ripresa via checkpoint e idempotenza. Eventuali Parquet/indici sono viste derivate ricostruibili. Nessun file/part già pubblicato viene sovrascritto o cancellato.

### 14.5 Dubbi ancora aperti

Restano da verificare: contenuto e schema interni dello ZIP Daily; formati, schema e copertura dei file FRATTAB M5; contenuto delle directory M5 `CAC2_EURONEXT`, `instruments` e `runs`; granularità delle osservazioni; supporto effettivo JSONL.GZ/Parquet nel flusso Termux; chiavi identità storiche; deduplicazione logica; `published_at` PRR; calibrazione confidence/pesi. Fino a misure e audit, nessun punteggio numerico composito o livello HIGH viene attribuito per semplice concordanza tra provider.

### 14.6 Gate iniziale

L'audit strutturale P0 ha verificato il remote rclone e creato la directory KNOWLEDGE, ma non ha ancora qualificato gli schemi interni Daily/M5. Segue ispezione controllata dei file reali, test con fixture, conflitti, run ripetuti, checkpoint e hash. Solo dopo si pubblicano i primi part MRC su MEGA. L'audit read-only è una fase iniziale, non un divieto permanente di scrittura: le successive estensioni append-only sono previste.


## 15. Accesso MRC alle altre basi MEGA e condizionamento scanner/bot

### 15.1 Decisione approvata

MRC_KNOWLEDGE è approvato come base logica sotto `mega:DATA/MRC/`, con area dedicata proposta `mega:DATA/MRC/KNOWLEDGE/`. Il percorso fisico, l'esistenza della directory e la possibilità di accesso remoto restano da verificare nell'audit P0: l'approvazione architetturale non equivale a prova di accesso, creazione o popolamento su MEGA.

MRC non deve essere isolato in questa directory. Deve poter leggere, con reader selettivi e permessi read-only, le altre tabelle MEGA necessarie alla conoscenza e ai benchmark. L'inventario P0 stabilirà quali tabelle sono effettivamente presenti, i percorsi reali, i formati e i permessi. Fonti attese da verificare: Daily, FRATTAB M5, Master identità/listing, archivi storici OHLCV, benchmark/campioni/outcome, PRR, cataloghi, mapping e corporate actions. L'elenco è estendibile sulla base dell'inventario, non una dichiarazione di esistenza.

Per ogni fonte il registro MRC deve contenere path reale, producer, formato/schema/versione, permessi, identità, timeframe, timezone, valuta, copertura, manifest/hash, checkpoint, frequenza aggiornamento, limiti e stato di qualificazione. Reader distinti per fonte/formato, streaming/chunking e selezione dei soli campi necessari. Le fonti restano intatte; join e normalizzazioni sono viste derivate con lineage. MRC_KNOWLEDGE conserva riferimenti/hash e risultati necessari, non copie integrali indiscriminate.

### 15.2 Separazione permessi e scritture

- Sorgenti MEGA: lettura, senza permessi di cancellazione o sovrascrittura da parte dei reader MRC.
- Area MRC_KNOWLEDGE: scrittura solo di nuovi part immutabili e nuovi manifest/versioni, dopo verifica del path e del supporto effettivo; mai sovrascrivere o cancellare part già pubblicati.
- Fonti assenti/inaccessibili/non qualificate: GAP/UNAVAILABLE esplicito; le altre fonti compatibili continuano a essere utilizzate.
- Nessun DB transazionale con journal/lock direttamente nella directory sincronizzata.

### 15.3 Condizionamento di scanner e bot

Gli output MRC sono inizialmente solo contesto diagnostico. La promozione avviene separatamente:
1. **SHADOW:** nessun effetto su scanner, TOP, ranking, filtri, segnali, Telegram o risposte bot.
2. **SCANNER-ASSIST:** dopo gate e test, annotazioni/priorità/spiegazioni aggiuntive; baseline scanner sempre conservata.
3. **BOT-ASSIST:** dopo gate distinto, contesto esplicito nelle risposte; distinguere osservazioni, feature, ipotesi e assenza di evidenza.
4. **OPERATIVA:** qualunque effetto su selezione candidati, ranking, soglie o segnali richiede benchmark out-of-sample, regressioni, telemetria, policy versionata e approvazione esplicita.

Ogni confronto usa stessi strumenti, sample ID e timestamp tra baseline e variante MRC. Misurare differenze di candidati inclusi/esclusi, ranking, segnali, precisione/recall, copertura, conflitti, latenza e risorse. Un dato assente o non maturo non deve diventare automaticamente una penalizzazione: applicare solo policy esplicite e versionate. Nessun output MRC sovrascrive il dato o segnale originale.

Se MRC o una fonte MEGA è indisponibile, scanner e bot devono degradare al comportamento baseline, registrando la causa. Nessuna modalità TEST/SHADOW deve produrre effetti collaterali.

### 15.4 Nuove attività

| ID | Attività | Stato iniziale | Evidenza necessaria |
|---|---|---|---|
| MRC-014 | Inventariare e qualificare tutte le tabelle MEGA necessarie; creare registro fonti e verificare reader read-only | OPEN / ACCESS_PENDING | path reali, permessi, schema, hash, copertura e test di lettura |
| MRC-015 | Definire contratto output MRC verso scanner/TOP/bot con baseline e fallback | SPEC_READY | schema payload, test di regressione, log differenze |
| MRC-016 | Implementare reader selettivi/streaming per le fonti effettivamente verificate | BLOCKED_BY_P0 | fixture reali sanitizzate e formati qualificati |
| MRC-017 | Benchmarkare SHADOW, SCANNER-ASSIST e BOT-ASSIST separatamente | BLOCKED_BY_MRC-014/015 | paired benchmark, telemetria e gate di promozione |

### 15.5 Limite dello stato corrente

La decisione architetturale è approvata; il remote `mega` e i listing dei percorsi verificati rispondono, e `mega:DATA/MRC/KNOWLEDGE/` è stata creata e listata. La base KNOWLEDGE è vuota: nessun part/manifest pubblicato. Il primo inventario ha identificato FRATTAB M5 e Daily ZIP; non ha ancora qualificato gli schemi né la copertura. Il gate successivo è l'ispezione dei contenuti, senza modifiche alle basi sorgente.


## 16. Baseline tecnica post-PR #59 e piano di completamento

### 16.1 Stato verificato del codice su main

PR #59 è già stata **merged** il 2026-12-07, merge commit `82873f992dbfe011ecd15bb6f10d32296f6b645f`. Non è una PR ancora da integrare: il lavoro corrente è il completamento evolutivo della tranche MRC/TOP introdotta da quella PR, rispettando la sua delimitazione storica.

Verifica del codice corrente:
- `mrc_top.py` implementa una riconciliazione deterministica dei candidati già raccolti da TOP; supporta callback opzionali `history_loader` e `lineage_reader`, con query limitate e riduzione dei risultati a metadati.
- `top_scanner.py` invoca attualmente `mrc_reconcile(merged, limit=10)`: non passa `history_loader` né `lineage_reader`. Quindi le callback opzionali non sono collegate al runtime TOP.
- Il callsite corrente conserva la modalità SHADOW: l'output MRC è diagnostico e non modifica ranking, score, direzione, segnali, report, PNG o registry.
- La presenza delle callback in `mrc_top.py` non equivale a un reader Daily/FRATTAB già operativo.
- La specifica MRC_KNOWLEDGE v0.2 è pubblicata; non si dichiara ancora un archivio fisicamente popolato finché non è stato eseguito il bootstrap con manifest e hash verificati.

Questi fatti delimitano il punto di partenza e impediscono di attribuire a PR #59 capacità che il callsite non utilizza.

### 16.2 Valutazione della PR #53

La branch `mrc/provider-benchmark-validation-20261203` è stata confrontata con il main corrente il 2026-12-08: risulta **divergente, 17 commit avanti e 132 indietro** rispetto a main. Non deve essere mergiata direttamente né usata come base di rilascio.

Sono riutilizzabili come materiale tecnico, dopo revisione:
- `mrc_data_quality.py` e i relativi test;
- `mrc_benchmark.py` e i relativi test;
- il protocollo provider/benchmark.

La validazione storica di 17 test sulla branch non dimostra compatibilità con il main attuale. I moduli vanno portati selettivamente, corretti e ritestati contro il contratto MRC v1.4 e le identità listing correnti. In particolare, la qualità deve distinguere correttamente UNAVAILABLE da INVALID, PARTIAL da STALE, e conservare completezza, freschezza, maturità e provenienza come dimensioni separate. Il benchmark deve mantenere paired sample/time, outcome maturi, denominatori e coorti intraday/weekly separate.

### 16.3 Fondazione implementativa: ordine vincolante

**Fase A — Accesso e inventario MEGA**
- Usare il remote MEGA già configurato e funzionante nell'ambiente operativo esistente; non ricreare account o configurazioni.
- Enumerare i percorsi effettivi sotto `mega:DATA/`, individuando Daily, FRATTAB M5, Master/identità, archivi storici, benchmark/outcome, PRR e cataloghi ausiliari realmente presenti.
- Registrare path, schema/formato, hash/manifest, dimensioni, copertura, timestamp, valuta, identità, permessi e stato di lettura.
- La sola enumerazione/lettura non modifica le sorgenti. Nessuna cancellazione o sovrascrittura di dati acquisiti.

**Fase B — Reader e contratto sorgente**
- Un adapter read-only per fonte/formato; streaming/chunking, selezione campi e limiti espliciti.
- Supportare i formati soltanto dopo averli rilevati: non presumere CSV/JSONL/JSONL.GZ/Parquet uniformi.
- Conservare identità listing, ISIN, MIC, provider, valuta, sessione, timezone e timestamp originali.
- Reader indisponibile o record non interpretabile produce GAP/UNAVAILABLE/CONFLICT, non dati sintetici.

**Fase C — Qualità, lineage e MRC_KNOWLEDGE**
- Validare schema, identità, cronologia, duplicati, OHLCV, freschezza e stato barra.
- Separare record grezzi, osservazioni normalizzate e feature derivate.
- Ogni feature porta algoritmo/versione, input record IDs e hash sorgente.
- Scrivere solo nuovi part e nuovi manifest nell'area MRC dopo verifica del percorso; pubblicare il manifest soltanto dopo verifica SHA-256 e conteggi.
- Ripresa idempotente via checkpoint; un'interruzione non deve duplicare o perdere acquisizioni già confermate.

**Fase D — Integrazione SHADOW**
- Collegare prima i reader a un orchestratore MRC indipendente dal callsite TOP.
- TOP riceve un payload diagnostico opzionale, versionato e non bloccante; nessuna modifica al risultato baseline.
- Se MRC/MEGA non sono disponibili, TOP e bot proseguono come prima e registrano il fallback.
- Verificare che nessuna query MRC avvii nuovi collector o richieste Internet duplicate.

**Fase E — Benchmark e promozione**
- Confrontare baseline e MRC sugli stessi sample ID, strumenti, timestamp e orizzonti.
- Distinguere B0 Daily, B1 Daily+M5, B2 Daily+M5+Internet, B3 Daily+M5+Internet+PRR.
- Misurare precisione, recall, copertura, falsi positivi/negativi, outcome maturi, latenza e risorse.
- SCANNER-ASSIST e BOT-ASSIST restano gate successivi separati; OPERATIVA richiede approvazione esplicita.

### 16.4 Criterio di completamento della fondazione

La fondazione è pronta quando: (a) il remote MEGA esistente è leggibile dal runtime previsto; (b) i percorsi e formati reali sono inventariati; (c) i reader sono read-only e coperti da fixture reali/sanitizzate; (d) MRC_KNOWLEDGE riceve almeno un primo part verificato con manifest e lineage; (e) TOP/bot restano invariati in SHADOW e degradano correttamente al baseline; (f) test e report documentano copertura, lacune e risorse.

Nessun deploy Render, nessuna promozione di modalità e nessun cambiamento ai segnali operativi è incluso automaticamente in questa fondazione.

## 17. Esito inventario MEGA e consolidamento della fondazione — 2026-12-08

### 17.1 Evidenze strutturali ricevute da Termux

L'audit rclone ha restituito exit code 0 per il listing del remote e dei percorsi effettivamente presenti. Le seguenti evidenze sono limitate ai nomi/metadati mostrati nel rapporto; non dimostrano ancora la validità dei contenuti interni.

| Percorso | Evidenza | Stato |
|---|---|---|
| `mega:DATA/FRATTAB/` | presenti `SHA256SUMS.txt`, `acquisition_benchmark.csv`, `coverage_master.csv`, `feature_readiness.csv`, `instrument_catalog.csv`, `scan_index.csv`, `scanner_benchmark.csv`, `scanner_requirements.csv` | PRESENTE; contenuti/schema da qualificare |
| `mega:DATA/FRATTAB/M5/` | directory `CAC2_EURONEXT`, `instruments`, `runs` | PRESENTE; inventario ricorsivo dei file non ancora acquisito integralmente |
| `mega:SIMULAZIONARIO_STORICO/data/DAILY/DAILY_DEFINITIVO_20261206_211105/` | ZIP `SIMULAZIONARIO_DAILY_DEFINITIVO_20261206_211105.zip`, 8.237.889 byte, MIME ZIP, ModTime 2026-12-06T20:13:04Z, listing exit code 0 | PRESENTE; indice e contenuti interni non ancora ricevuti/verificati |
| `mega:DATA/MRC/KNOWLEDGE/` | creata con `rclone mkdir`; successivo `rclone lsd` exit code 0, output vuoto | DIRECTORY CREATA E VUOTA |
| `mega:DATA/DAILY/` | directory not found | NON È IL PATH DAILY RILEVATO |
| `mega:SIMULAZIONARIO_STORICO/data/INTRADAY_5M/` | directory not found | NON INDIVIDUATA; FRATTAB/M5 è il percorso M5 presente |
| `mega:DATA/MRC/` prima della creazione | directory not found | risolta dalla creazione di KNOWLEDGE |
| `mega:DATA/MASTER/`, `mega:DATA/INDICI/`, `mega:DATA/ARCHIVIO/`, `mega:DATA/BENCHMARK/`, `mega:DATA/PRR/` | directory non trovate nei path testati | NON INDIVIDUATE in quei percorsi; non dichiarare inesistenza globale |

È stata inoltre vista `mega:DATA/data/Cast/` con otto directory personaggio: non è una fonte di mercato e resta fuori dai reader MRC.

### 17.2 Limiti dell'ultimo audit approfondito

Il rapporto finale completo non è stato trasferito nella conversazione. È stato ricevuto soltanto il riepilogo conclusivo e il metadato ZIP. Inoltre lo script di audit conteneva una chiusura prematura di stdout prima della stampa finale del rapporto. Pertanto non si dichiarano completati:
- lettura effettiva dei contenuti CSV e verifica del loro SHA-256 contro `SHA256SUMS.txt`;
- inventario ricorsivo dei file sotto le tre directory FRATTAB/M5;
- download temporaneo, test d'integrità e indice interno dello ZIP Daily;
- schema, granularità, identità, timeframe, valuta, timezone e copertura dei dati.

La dimensione dello ZIP è sotto la soglia prevista per un'ispezione temporanea; ciò consente il passo tecnico successivo, ma non prova che esso sia stato eseguito con successo.

### 17.3 Decisioni di consolidamento

1. PR #59 resta MERGED e immutata; il consolidamento è un'evoluzione del main, non una riapertura della PR storica.
2. FRATTAB è il producer M5 esistente: MRC deve leggerlo e non creare un collector duplicato.
3. Il reader Daily deve puntare al percorso storico effettivamente trovato e ispezionare lo ZIP senza modificarlo.
4. KNOWLEDGE è ora una directory remota verificata, ma vuota. Non dichiarare bootstrap, popolamento o manifest pubblicati.
5. Le directory mancanti nei path testati sono GAP di inventario, non prova dell'assenza assoluta di quelle fonti da ogni area MEGA.
6. Nessun reader va collegato al callsite TOP finché gli schemi reali non sono stati letti e testati con fixture.
7. Il callsite TOP resta SHADOW diagnostico e baseline invariata; nessun deploy Render è incluso.

### 17.4 Prossime attività e criteri di chiusura

| ID | Attività | Stato aggiornato | Criterio di chiusura |
|---|---|---|---|
| MRC-014A | Inventario strutturale MEGA | PARZIALMENTE COMPLETATO | completare inventario ricorsivo e registro fonti con evidenze |
| MRC-014B | Qualificazione Daily ZIP | PENDING | ZIP test OK, elenco membri, schema, identità, copertura e hash |
| MRC-014C | Qualificazione FRATTAB CSV/M5 | PENDING | checksum riconciliati, header/schema e file M5 inventariati |
| MRC-015 | Contratto output MRC e fallback | SPEC_READY | payload versionato e test di regressione |
| MRC-016 | Reader selettivi/streaming | BLOCKED_BY_014B_014C | adapter separati, read-only, fixture reali/sanitizzate, test |
| MRC-017 | Benchmark SHADOW e fasi assistite | BLOCKED_BY_014_016 | paired benchmark, telemetria, risorse e gate separati |

**Stato complessivo:** consolidamento documentale della baseline completato; inventario MEGA strutturale parziale; reader e popolamento MRC_KNOWLEDGE non ancora implementati.
