# MRC_KNOWLEDGE — schema canonico della base MEGA

**Versione 0.3 · base logica approvata; directory MEGA verificata e creata, contenuto ancora da qualificare**
**Destinazione fisica verificata:** `mega:DATA/MRC/KNOWLEDGE/` (directory creata/verificata via rclone l'08-12-2026; listing vuoto al controllo). Nessun part o manifest MRC è ancora stato pubblicato.
**Scopo:** consolidare conoscenza MRC progressivamente, anche con fonti o campi parziali, senza alterare gli archivi sorgente.

## 1. Decisione architetturale

MRC_KNOWLEDGE è un archivio derivato e append-only. Non sostituisce Daily, FRATTAB, Internet o PRR e non li copia integralmente per principio. Conserva:
- osservazioni e riferimenti alle fonti utilizzate;
- feature e conoscenze derivate con algoritmo/versione;
- eventi e contesto PRR;
- lacune, conflitti, mapping incerti e decisioni di qualità;
- lineage sufficiente a ricostruire ogni risultato.

Le fonti raw restano autonome. MRC legge i sorgenti, produce nuove unità immutabili e aggiunge manifest/versioni. Nessun dato acquisito può essere cancellato o sovrascritto.

## 2. Layout logico proposto

```text
mega:DATA/MRC/
  KNOWLEDGE/
    observations/YYYY/MM/DD/part-<run_id>.jsonl.gz
    features/YYYY/MM/DD/part-<run_id>.jsonl.gz
    events/YYYY/MM/DD/part-<run_id>.jsonl.gz
    gaps_conflicts/YYYY/MM/DD/part-<run_id>.jsonl.gz
    manifests/manifest-<sequence>.json
    catalogs/instrument_identity_versions.jsonl
    catalogs/feature_definitions.jsonl
    reports/audit-<run_id>.json
```

Ogni part è un nuovo file immutabile. Non aggiungere dati a un file già pubblicato: creare un nuovo part e un nuovo manifest. JSONL.GZ è il formato iniziale interoperabile; eventuali Parquet/indici acceleratori sono viste derivate ricostruibili, non unica copia della conoscenza.

**Da verificare:** percorso MEGA effettivo, API/strumento di accesso disponibile, capacità di lettura streaming, naming e limiti di sincronizzazione. Il percorso qui sopra è una proposta, non prova di accesso o creazione già avvenuta.

## 3. Record comune

Ogni record deve contenere almeno:

| Campo | Significato |
|---|---|
| `record_id` | ID deterministico o univoco della registrazione |
| `record_type` | OBSERVATION, FEATURE, EVENT, GAP, CONFLICT, DECISION |
| `schema_version` | versione dello schema |
| `instrument_key` | identità canonica dello strumento/listing, nullable per eventi macro generali |
| `ticker`, `isin`, `mic`, `listing_id` | identità sorgente/canonica senza accorpare listing distinti |
| `timeframe` | timeframe nativo o derivato, nullable se non applicabile |
| `valid_time` | quando il fatto/valore è valido nel mondo |
| `known_at` | quando l'informazione era conoscibile |
| `ingested_at` | quando MRC l'ha acquisita |
| `source_name` | Daily, FRATTAB, provider Internet, PRR o derivazione MRC |
| `source_record_id` | riferimento al record originale |
| `source_uri_or_path` | riferimento al file/partizione/endpoint |
| `source_sha256` | hash del file/oggetto sorgente o del blocco verificato |
| `currency` | valuta nativa, mai convertita implicitamente |
| `quality_status` | FRESH, STALE, PARTIAL, UNAVAILABLE, INVALID, CONFLICTED |
| `completeness` | campi attesi/presenti o percentuale con denominatore dichiarato |
| `confidence_status` | UNASSESSED, LOW, MEDIUM, HIGH, NOT_ENOUGH_EVIDENCE |
| `algorithm_id`, `algorithm_version` | obbligatori per record derivati |
| `input_record_ids` | riferimenti alle osservazioni/feature che hanno prodotto il record |
| `supersedes_record_id` | solo per relazione esplicita tra versioni; non cancella il precedente |
| `payload` | campi specifici del tipo di record |
| `limitations` | motivi, lacune e limiti noti |

I campi non disponibili restano null/assenti e la loro mancanza deve essere descritta. Mai usare 0, stringhe vuote o timestamp dedotti come sostituti di dato mancante.

## 4. Tipi di record

### OBSERVATION
Osservazione sorgente o riferimento verificabile a un gruppo di osservazioni. Per OHLCV, payload con open/high/low/close/volume, unità volume, tipo barra, stato barra, origine NATIVE/DERIVED e metadati sessione. Non modificare la semantica della fonte.

### FEATURE
Risultato MRC: rendimenti, range, volatilità, indicatori, pattern, analogie, frequenze condizionate, livelli e statistiche. Deve dichiarare input, finestra, parametri, algoritmo, versione, unità e denominatore. Le feature derivate da input parziali devono riportare quali campi mancavano e quali metriche sono state escluse.

### EVENT
Evento PRR o altro contesto. Separare sempre `event_time/valid_time` da `published_at/known_at`; mantenere stato evento, fonte, revisione e timezone. Nessun look-ahead.

### GAP / CONFLICT
Descrive dato assente, copertura non verificata, conflitto tra fonti, identità ambigua, timestamp incoerente o qualità insufficiente. Deve contenere scope, periodo, strumenti, fonti coinvolte, severità, motivo, stato di risoluzione e riferimenti ai record interessati. Risolvere significa aggiungere un nuovo record di decisione/risoluzione, non cancellare la segnalazione precedente.

### DECISION
Registra una decisione versionata su mapping, ammissione, esclusione, priorità o interpretazione, con motivazione, autore/processo, timestamp e riferimenti probatori. Non sovrascrivere la decisione precedente.

## 5. Uso di dati parziali

La mancanza di una fonte non blocca l'intero strumento o l'intero modello. La disponibilità è valutata per strumento, listing, timeframe, intervallo, campo e uso statistico.

Esempi:
- OHLC senza volume può alimentare range e rendimenti, ma non indicatori o conclusioni che richiedono volume.
- Prezzo snapshot senza OHLCV può servire per stato/metadata audit, non per benchmark intraday OHLCV.
- Daily disponibile e M5 assente: B0 è calcolabile; B1 resta non disponibile per quel campione.
- Evento PRR senza published_at affidabile può essere mostrato come contesto non utilizzabile nel backtest point-in-time.
- Una fonte discordante non viene mediata automaticamente: si conservano entrambe, si marca CONFLICTED e si applica una regola di priorità solo se documentata.

Ogni output deve esporre `coverage_numerator`, `coverage_denominator`, periodo, campi richiesti/presenti, fonti escluse e motivi. Le percentuali senza denominatore non sono ammesse.

## 6. Maturità e affidabilità

Separare qualità del dato, completezza e maturità statistica: non comprimerle in un singolo punteggio opaco.

- Qualità: FRESH / STALE / PARTIAL / UNAVAILABLE / INVALID / CONFLICTED.
- Completezza: campi presenti rispetto ai campi necessari per quello specifico calcolo.
- Maturità: NON_DISPONIBILE / PROVVISORIA / VALIDATA.
- Evidenza: campione, periodo, outcome maturati, denominatore, intervallo di confidenza quando calcolabile.

HIGH confidence non può essere assegnata solo perché più provider concordano se sono dipendenti o derivano dalla stessa fonte. Pesi e soglie devono essere calibrati out-of-sample; fino ad allora usare status descrittivi e NOT_ENOUGH_EVIDENCE.

## 7. Idempotenza, integrità e append-only

- Calcolare ID deterministici da identità, timestamp, fonte, tipo record e versione logica, conservando anche gli ID sorgente.
- Ogni run ha `run_id`, input manifest/hash, parser version, start/end, esito e checkpoint.
- Ripetere un run non deve duplicare logicamente record già pubblicati: registrare nel manifest gli elementi già presenti e aggiungere solo nuove unità.
- Ogni part è immutabile e ha SHA-256, conteggio record, schema version e intervallo temporale.
- Il manifest successivo elenca i part precedenti e nuovi, con hash e stato; i manifest precedenti restano conservati.
- Scrittura: staging locale -> validazione -> upload nuovo part -> verifica hash remoto -> nuovo manifest. Mai pubblicare il manifest prima della verifica del part.
- Ripresa dopo interruzione dal checkpoint; nessuna pulizia automatica di dati/part già pubblicati.
- Evitare DB transazionale con journal/lock nella cartella sincronizzata MEGA.

## 8. Benchmark e conoscenza incrementale

La tabella consente benchmark paired, ma non li sostituisce:
- B0 Daily;
- B1 Daily + FRATTAB M5;
- B2 Daily + M5 + Internet;
- B3 Daily + M5 + Internet + PRR.

Per ciascuna variante salvare sample IDs comuni, timestamp decisionale, input lineage, coverage, outcome maturity, metriche e costo risorse. Se una variante non ha dati sufficienti, dichiarare campione non confrontabile o NOT_ENOUGH_EVIDENCE; non completare artificialmente i campioni.

## 9. Dubbi e decisioni da risolvere nell'audit P0

| Punto | Stato | Regola provvisoria |
|---|---|---|
| Percorso MEGA e accesso rclone | PARZIALMENTE VERIFICATO | remote `mega` leggibile; `mega:DATA/MRC/KNOWLEDGE/` creata e listabile; reader applicativi e permessi effettivi di scrittura append-only da qualificare |
| Formati reali Daily e M5 | DA VERIFICARE | parser separati, non presumere schema uniforme |
| Granularità OBSERVATION (riga per barra o riferimento a part) | DA VALIDARE | preferire riferimenti a part/hash per evitare duplicazione massiva; materializzare righe solo dove necessario |
| Formato canonico di output | PROPOSTA | JSONL.GZ immutabile; indici/Parquet derivati se supportati |
| Chiave identità e cambi listing | DA VERIFICARE | ISIN + MIC + listing/versione temporale, ticker non sufficiente |
| Duplicati tra provider | DA DEFINIRE | preservare ogni fonte; dedup logica solo nelle viste, mai cancellazione |
| Calibrazione confidence/pesi | NON DISPONIBILE | nessun punteggio numerico finché non calibrato |
| Eventi PRR retrospettivi | DA VERIFICARE | richiedere published_at per uso point-in-time |
| Accesso remoto MEGA effettivamente disponibile | VERIFICATO VIA RCLONE PER LISTING/CREAZIONE | non equivale a reader applicativi validati né a pubblicazione di part/manifest MRC |

## 10. Criteri di accettazione iniziali

1. Un audit read-only produce inventario, hash, schema, copertura e lacune senza modificare i sorgenti.
2. Una fixture parziale viene ammessa solo per le feature compatibili con i campi disponibili.
3. Dati mancanti non diventano zero e non generano OHLC sintetico.
4. Un conflitto resta visibile e tracciato.
5. Un secondo run identico è idempotente.
6. Una nuova osservazione crea nuovi record/part senza modificare i precedenti.
7. Ogni feature è riproducibile da input hash e versione algoritmo.
8. Il manifest punta solo a part verificati.
9. Il sistema riprende da checkpoint dopo interruzione.
10. Report espone copertura, maturità e limiti per strumento/timeframe.

**Stato v0.3:** directory `mega:DATA/MRC/KNOWLEDGE/` creata e verificata via rclone; attualmente vuota. Nessun dato sorgente è stato modificato. L'inventario ha individuato FRATTAB M5 e lo ZIP Daily, ma gli schemi interni, la copertura e la validità dei contenuti non sono ancora qualificati. Nessun part/manifest MRC è stato pubblicato.


## 11. Contratto di lettura delle altre basi MEGA

MRC_KNOWLEDGE non è un silo e non sostituisce le basi sorgente. MRC deve disporre di reader selettivi, read-only sui sorgenti, per tutte le tabelle MEGA necessarie ai casi d'uso approvati. L'inventario P0 determina i percorsi effettivi: non si presume che nomi, formati o directory qui elencati siano già presenti.

Fonti da censire e rendere leggibili, se presenti e pertinenti:
- Daily e relativi manifest/cataloghi storici;
- FRATTAB M5 e relativi checkpoint/manifest;
- Master strumenti, identità listing, ISIN, MIC, valute, mapping ticker e versioni temporali;
- archivi storici OHLCV, benchmark e campioni/outcome già acquisiti;
- PRR e calendari/eventi con provenienza e timestamp di pubblicazione;
- tabelle ausiliarie, cataloghi, corporate actions e metadati necessari a interpretare le serie.

Per ciascuna tabella il registro fonti deve riportare: source_id, path reale, owner/sistema produttore, formato/schema/versione, modalità di accesso, permessi, granularità, identità, timezone, valuta, intervallo/copertura, hash/manifest, checkpoint, frequenza di aggiornamento, limiti noti e stato di qualificazione.

Regole:
1. Separare i reader per fonte e formato; usare streaming/chunking e projection dei soli campi richiesti.
2. Lettura dei sorgenti senza modificarli. Ogni normalizzazione o join produce una vista derivata separata con lineage e hash degli input.
3. Il catalogo delle fonti è versionato e può crescere: nuove tabelle pertinenti si aggiungono senza cambiare retroattivamente il significato delle precedenti.
4. Se una fonte è assente, inaccessibile o non qualificata, registrare GAP/UNAVAILABLE e proseguire con le altre fonti compatibili.
5. Non assumere che un file sia tabellare uniforme né che una copia locale sia più aggiornata della base MEGA; verificare manifest e hash.
6. Nessun reader deve avere permessi di cancellazione o sovrascrittura sui dati sorgente. La scrittura MRC è limitata a nuovi part e nuovi manifest nella propria area, dopo verifica del percorso effettivo.
7. Le tabelle sorgente non vanno duplicate integralmente in MRC_KNOWLEDGE: preferire riferimenti immutabili/hash e materializzare osservazioni/feature solo quando serve a un calcolo, audit o benchmark.

## 12. Contratto di consumo da scanner e bot

Gli output MRC devono essere pubblicati come contesto versionato e tipizzato, non come ordini o segnali impliciti. Ogni payload consumabile deve indicare almeno strumento/listing, timeframe, valid_time, known_at, source lineage, qualità, completezza, maturità, copertura, versione algoritmo e limitazioni.

La progressione obbligatoria è:
- **SHADOW:** calcolo e registrazione paralleli; nessuna influenza su scanner, ranking, filtri, segnali, TOP, Telegram o risposte bot.
- **SCANNER-ASSIST:** solo dopo gate specifico, MRC può aggiungere annotazioni, contesto, priorità o spiegazioni ai candidati; il risultato baseline dello scanner resta visibile e confrontabile.
- **BOT-ASSIST:** solo dopo gate separato, MRC può fornire contesto esplicito alla risposta del bot; il bot deve distinguere dato osservato, feature derivata, ipotesi e assenza di evidenza.
- **OPERATIVA:** eventuale influenza su ammissione/esclusione candidati, ranking, soglie o segnali richiede benchmark out-of-sample, test di regressione, misure risorse, versionamento della policy e approvazione esplicita dell'utente.

Ogni esperimento confronta baseline senza MRC e variante con MRC sugli stessi sample ID e timestamp. Registrare cambiamenti di candidati inclusi/esclusi, ordine/ranking, spiegazioni, segnali, falsi positivi/negativi, copertura, recall, precisione, conflitti, latenza e risorse. Non consentire che una feature mancante o non matura penalizzi automaticamente un titolo: stato sconosciuto resta neutro/esplicito secondo policy versionata. Nessun output MRC può sovrascrivere il dato o il segnale originario.

Scanner e bot devono poter operare anche se MRC_KNOWLEDGE o una fonte MEGA è temporaneamente indisponibile: fallback al comportamento baseline, con log della degradazione. Le modalità TEST/SHADOW non devono produrre effetti collaterali.

## 13. Attività conseguenti

- MRC-014 — inventariare e qualificare tutte le tabelle MEGA necessarie a MRC, costruire il registro fonti e verificare i reader read-only.
- MRC-015 — definire e testare il contratto di output MRC verso scanner, TOP e bot, con baseline/fallback e telemetria delle differenze.
- MRC-016 — implementare progressivamente i reader selettivi e streaming dopo audit dei formati reali.
- MRC-017 — benchmarkare separatamente SHADOW, SCANNER-ASSIST e BOT-ASSIST; nessuna promozione operativa automatica.
