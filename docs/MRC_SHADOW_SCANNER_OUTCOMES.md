# MRC SHADOW — registro universale delle rilevazioni e degli outcome

**Stato:** fondazione implementata su branch isolato; non attivata nei comandi operativi.
**Modalità obbligatoria:** \`SHADOW\`.
**Effetto operativo:** nessuno. MRC non può cambiare segnali, filtri, ranking, soglie o output degli scanner.

## Obiettivo

Registrare la prima rilevazione di ciascuna famiglia scanner e valutarla solo dopo che l'orizzonte è maturato. Il record iniziale è congelato; scansioni successive non lo riscrivono. Gli outcome sono record separati e append-only.

## Priorità statistica

L'ordine di lettura e revisione è:

1. \`CANDLE\` — priorità statistica primaria per pattern \`/CANDELE\`.
2. \`FRATTALI\`
3. \`LONG\`
4. \`SHORT\`
5. \`TREND\`
6. \`BANDS_CLOUD\`
7. \`GAP_FAKE\`

La priorità non altera i denominatori né nasconde gli insuccessi. Per ogni famiglia vengono esposti rilevazioni, positivi, negativi, ambigui, pendenti, non disponibili, non valutabili, denominatore maturo, tasso positivo e tasso negativo. È disponibile anche una vista separata per comando (ad esempio `/canDELE`, `/trend`) quando il chiamante fornisce `command_id`; non sostituisce le statistiche per scanner. I campioni senza outcome maturo non entrano nelle percentuali. Gli ambigui same-bar non sono né successi né fallimenti.

## Contratto di prima rilevazione

Ogni osservazione richiede scanner, ticker o listing, MIC, timeframe, timestamp della barra chiusa, pattern/event code e direzione. Congela anche entrata, stop, target, orizzonte, versione scanner, hash del manifest dati e snapshot delle feature. L'ID deterministico include scanner, listing, MIC, timeframe, timestamp barra, pattern e direzione: due scanner che rilevano lo stesso pattern non si sovrascrivono.

Gli eventi e gli outcome sono separati per timeframe. M1 può essere una granularità decisionale degli scanner quando la serie è canonica, chiusa e validata; non viene confuso con tick o order flow. La provenienza e la qualità della serie devono essere conservate in ogni record.

## Outcome

\`evaluate_mature_outcome\` è una funzione pura: riceve barre già chiuse provenienti da un adapter di archivio certificato. Verifica timestamp successivi alla rilevazione, ordinamento, duplicati e OHLC coerenti. I livelli sono quelli congelati alla prima osservazione.

Esiti ammessi:
- \`TARGET_FIRST\`, \`HORIZON_POSITIVE\`;
- \`STOP_FIRST\`, \`HORIZON_NEGATIVE\`;
- \`AMBIGUOUS_SAME_BAR\`;
- \`PENDING\`, \`UNAVAILABLE\`, \`NOT_EVALUABLE\`.

L'uso statistico richiede un'origine allowlist (\`FRATTAB_CERTIFIED\`, \`HISTORICAL_ARCHIVE_CERTIFIED\`, \`MRC_CERTIFIED_ARCHIVE\`) e SHA-256 del manifest. Yahoo Finance non è un'origine ammessa. L'allowlist è un gate di provenienza dichiarata: l'adapter che fornisce i dati deve dimostrare realmente l'hash e lo stato certificato; il solo nome della sorgente non certifica un archivio.

## Separazione SHADOW

Il modulo non importa scanner, non invoca provider, non modifica i candidati e non contiene funzioni di emissione segnali. Produce solo osservazioni, outcome e report. L'integrazione negli scanner dovrà chiamare il recorder in modo non bloccante e isolato: un errore MRC non deve interrompere o modificare lo scanner operativo.

## Apprendimento e verifica

Solo outcome maturi, direzionali e con manifest sorgente e dati validi sono candidabili a dataset di conoscenza. I record pending, unavailable, ambiguous e not-evaluable restano archiviati ma non diventano etichette negative. Prima di assistere gli scanner servono:

- replay riproducibile con versioni scanner congelate;
- separazione temporale train/validation/test e walk-forward;
- confronti paired sugli stessi listing, barre e finestre;
- metriche per scanner, pattern, timeframe, regime e listing;
- numerosità e intervalli di confidenza, non solo percentuali;
- controllo leakage e verifica indipendente fuori campione;
- approvazione esplicita per qualsiasi futura assistenza operativa.

## Stato delle integrazioni

Questa prima implementazione consegna il ledger, la valutazione outcome, i report per scanner e i test unitari. Non collega ancora i sette scanner live, non legge direttamente l'archivio OHLCV e non addestra un modello. Questi passaggi richiedono adapter verificati e test d'integrazione separati. Fino ad allora MRC raccoglie soltanto quando il chiamante gli passa osservazioni esplicite; non si dichiara una raccolta automatica già attiva.


### 12.6 Implementazione CANDLE shadow — stato consolidato

Sono stati aggiunti su PR #79 i moduli:
- `scanner_ledger.py`: archivio separato per scanner in `data/scanners/<SCANNER>/{events,outcomes,stats,manifests}/`; record JSONL append-only, idempotenza, conflitti immutabili rifiutati, catena SHA-256 per rilevare alterazioni/troncamenti, lock di scrittura su sistemi con `fcntl`, statistiche rigenerabili.
- `candle_outcomes.py`: valutatore puro e indipendente dal detector; richiede una policy esplicita e congelata (orizzonte, target, stop, fascia neutra), barre future chiuse, ordinate e successive alla chiusura dell'evento, e provenienza dichiarata allowlist con manifest SHA-256.
- `candle_shadow.py`: adattatore non operativo che trasforma le osservazioni CANDLE in record persistenti, congelando listing, timeframe, versione/configurazione, chiusura barra e prezzo di riferimento.

La prima cartella concreta è `data/scanners/CANDLE/`; lo stesso contratto è predisposto per GAP, FAKE, VOLUME, CLOUD, BANDS, LONG, SHORT e TREND. Ogni scanner mantiene eventi, outcome, snapshot statistici e manifest separati. Gli aggregati sono segmentati per timeframe, pattern, listing e versione scanner; il tasso direzionale usa soltanto conferme e smentite mature. Neutral, ambigui, pending, unavailable, errori e non valutabili restano conteggiati ma fuori dal denominatore. Le percentuali includono intervallo Wilson 95% e soglia informativa predefinita di 30 casi maturi.

Il valutatore distingue TARGET_FIRST / STOP_FIRST, esito positivo/negativo a orizzonte e HORIZON_NEUTRAL. Se target e stop sono toccati nella stessa barra, l'esito è AMBIGUOUS_SAME_BAR e non viene contato come successo o fallimento. Il replay si ferma al primo tocco; senza maturazione dell'orizzonte resta PENDING. La policy non ha soglie predefinite intenzionalmente: ogni esperimento deve dichiarare e congelare i propri parametri, evitando di ottimizzarli a posteriori.

Importante: il prezzo di riferimento è la chiusura della barra che ha prodotto la figura, non una promessa di prezzo eseguibile. Queste etichette misurano il comportamento successivo del mercato, non un rendimento di strategia: non includono commissioni, slippage o modello di esecuzione. L'adapter di archivio dovrà attestare davvero timeframe, completezza, manifest e provenienza; la stringa source allowlist e il formato SHA-256 da soli non certificano i dati.

Nessun collegamento al comando operativo o al renderer è stato introdotto. Nessuna grafica modificata. I test sono stati aggiunti ma devono essere effettivamente eseguiti e verificati in CI prima di considerare il motore validato.


## Stato architetturale aggiornato (PR #79, 2026-12-12)

Il prototipo `mrc_shadow.py` descritto nelle sezioni precedenti è mantenuto per compatibilità e test di regressione, ma **non è il registro canonico** e non deve diventare una seconda fonte di verità. La persistenza canonica è ora per scanner in `scanner_ledger.py`; il primo adapter è `candle_shadow.py` e il valutatore specifico CANDLE è `candle_outcomes.py`. I futuri moduli MRC dovranno leggere e correlare questi registri, senza duplicare eventi o outcome e senza essere collegati ai comandi live prima dei gate di validazione.

## Tassonomia armonizzata degli esiti — versione 1.0.0

Il registro mantiene sempre il valore grezzo dell'evaluator in `status` e aggiunge una classe comune in `outcome_class`. La classe consente aggregazioni coerenti tra scanner differenti; non sostituisce né cancella il dettaglio specialistico.

| Classe comune | Significato | Esempi di status grezzo |
|---|---|---|
| `CONFIRMATION` | Il comportamento osservato ha soddisfatto la condizione di conferma congelata | `TARGET_FIRST`, `HORIZON_POSITIVE`, `CONFIRMED` |
| `CONTRADICTION` | Il mercato ha invalidato o contraddetto l'ipotesi verificata | `STOP_FIRST`, `HORIZON_NEGATIVE`, `CONTRADICTED` |
| `NEUTRAL` | L'orizzonte è maturato senza una risposta direzionale sufficiente | `HORIZON_NEUTRAL` |
| `AMBIGUOUS` | I dati non consentono di stabilire quale condizione sia avvenuta prima | `AMBIGUOUS_SAME_BAR` |
| `PENDING` | L'orizzonte o il ciclo dell'evento non è ancora maturato | `PENDING` |
| `UNAVAILABLE` | Dati o copertura necessari non disponibili | `UNAVAILABLE` |
| `NOT_EVALUABLE` | L'evento non è valutabile con la policy applicata | `NOT_EVALUABLE` |
| `ERROR` | Errore tecnico di valutazione o integrità | `ERROR` |

La classificazione conserva tre livelli distinti:

1. **Osservazione scanner** — record immutabile che dice che cosa lo scanner ha rilevato, quando, su quale listing/timeframe, con quale versione, configurazione, feature e manifest. L'osservazione non viene riscritta in base al futuro.
2. **Risposta del mercato** — record separato che descrive che cosa è avvenuto dopo, con policy, orizzonte, dati, provenienza e timestamp di valutazione. `outcome_class` è la categoria comune; `status` resta il risultato tecnico dettagliato.
3. **Dettaglio diagnostico** — campo opzionale `outcome_detail`, specifico del fenomeno: ad esempio `FALSE_BREAKOUT`, `FAILED_CONTINUATION`, `NO_FOLLOW_THROUGH`, `EXHAUSTION`, `PARTIAL_CONFIRMATION`, `GAP_PARTIAL_FILL`, `GAP_FILLED`, `GAP_INVALIDATED` o `GAP_EXPIRED`. Il dettaglio deve essere assegnato da una regola scanner/evaluator dichiarata e versionata; non viene dedotto automaticamente da una semplice smentita.

**Precisazione importante sui falsi:** una CONTRADICTION non equivale automaticamente a un falso positivo dello scanner. Per esempio, CANDLE può aver riconosciuto correttamente una figura e il movimento direzionale successivo può averla smentita. Il riconoscimento geometrico e l'efficacia dell'ipotesi sono due misure differenti. Etichette come `FALSE_BREAKOUT` vanno usate solo quando la regola specifica del relativo scanner definisce in modo verificabile che cosa costituisce un falso breakout. Errori, dati mancanti, neutralità e ambiguità non diventano mai falsi segnali.

Il modulo condiviso `scanner_outcome_taxonomy.py` normalizza gli status e impedisce che una classe dichiarata contraddica lo status grezzo. Il ledger produce inoltre le viste `by_outcome_class` e `by_outcome_detail`, oltre alle segmentazioni già presenti per scanner, timeframe, pattern, listing e versione. Le vecchie righe senza classe possono essere lette e normalizzate in fase di aggregazione; i nuovi record persistono classe e versione della tassonomia.

## Matrice storica per MRC e indirizzamento TOP

La memoria statistica va trattata come una matrice di evidenze, non come una classifica di scanner. Ogni riga primaria è un'osservazione immutabile; gli outcome sono collegati tramite `event_id`, senza copiare o modificare la riga originaria.

Le dimensioni minime per le successive analisi MRC sono:

- **Identità e contesto:** scanner, listing completo, classe strumento, mercato/provider, timeframe, sessione e regime quando disponibili.
- **Condizioni osservate:** pattern/event code, direzione, feature e valori congelati, volume/volatilità e qualità/disponibilità dei dati.
- **Provenienza e riproducibilità:** versione scanner, hash configurazione, manifest dati, hash del campione e versione della policy/evaluator.
- **Esito:** status grezzo, classe comune, eventuale dettaglio diagnostico, tempo alla maturazione, barre usate e stato di copertura.
- **Affidabilità statistica:** rilevazioni, maturi, conferme, contraddizioni, neutralità, ambigui, pending, unavailable, non valutabili, errori, denominatore, tassi e intervalli di confidenza.

MRC dovrà poter interrogare la matrice per scanner singolo, combinazioni di scanner, pattern, timeframe, listing e contesto. Le correlazioni tra scanner devono essere costruite come ipotesi distinte, su eventi allineati per listing e finestra temporale: la co-occorrenza non prova causalità e non deve duplicare gli stessi eventi nel denominatore. Le metriche aggregate devono mantenere visibili numerosità e copertura.

La sequenza prevista è: memoria append-only → outcome maturi verificati → statistiche segmentate → replay e validazione temporale fuori campione → valutazione delle combinazioni MRC → eventuale ranking/indirizzamento TOP. In questa fase la matrice è solo shadow: non addestra automaticamente, non modifica i pesi e non cambia i candidati TOP. Per l'apprendimento futuro sono necessari split temporali/walk-forward, confronti sugli stessi campioni, controlli di leakage e una soglia di numerosità; il minimo attuale di 30 casi è un filtro informativo iniziale, non una garanzia di validità predittiva.

GAP mantiene inoltre un ciclo di vita proprio (aperto, in avvicinamento, parzialmente riempito, riempito, invalidato, scaduto/non valutabile). Il riempimento è un fatto descrittivo; la sua valenza direzionale deve essere valutata separatamente con percorso, volumi e contesto. Un GAP aperto resta una potenziale evidenza aggiornata, non un fallimento e non un segnale automatico.

### Distinzione ulteriore: esito di mercato e qualità del rilevamento

Le classi `CONFIRMATION` e `CONTRADICTION` misurano la risposta del mercato rispetto all'ipotesi verificata; non costituiscono da sole una matrice di confusione del detector. Per calcolare veri `TRUE_POSITIVE`, `FALSE_POSITIVE`, `TRUE_NEGATIVE` e `FALSE_NEGATIVE` serve una seconda verità di riferimento, indipendente dallo scanner, e soprattutto la registrazione delle opportunità in cui lo scanner **non** ha emesso alcuna rilevazione. Il solo archivio degli eventi positivi non contiene il denominatore necessario per stimare i falsi negativi.

Quindi:
- `FALSE_BREAKOUT` può descrivere una rottura che il mercato ha successivamente negato, se la regola FAKE/GAP/TREND lo definisce e lo verifica;
- non significa automaticamente che il detector abbia sbagliato a riconoscere la rottura;
- un pattern CANDLE può essere geometricamente valido ma avere una risposta direzionale contraria;
- falsi positivi/negativi del riconoscimento saranno metriche distinte, attivabili solo con un protocollo indipendente di validazione e un registro delle opportunità/non-rilevazioni.

Questa separazione evita di penalizzare uno scanner perché una sua osservazione corretta non ha prodotto il movimento atteso e impedisce di dichiarare una precisione del detector senza aver misurato anche i casi mancati.



## Contratto definitivo della matrice MRC — v1.1

La matrice canonica è composta da tre piani indipendenti e collegati da identificativi immutabili. Non si deve mai comprimere tutto in un singolo campo "successo/fallimento".

### A. Qualità del rilevamento (scanner truth)

Risponde alla domanda: **lo scanner ha rilevato correttamente l'evento che dichiara di aver rilevato?**

Il record di osservazione conserva il fatto grezzo: scanner, event code, listing, barra, direzione, versione, configurazione, feature, qualità dati e manifest. Questo piano non usa il movimento successivo del prezzo per riscrivere la rilevazione.

La qualità del detector può essere misurata soltanto rispetto a una verità di riferimento indipendente e versionata. Quando sarà disponibile, il protocollo dovrà registrare:
- `reference_protocol_id` e relativa versione;
- `reference_label`: evento presente/assente secondo il protocollo indipendente;
- `reference_evidence_id` e manifest della fonte di verità;
- `opportunity_id`: ogni opportunità valutabile, anche quando lo scanner non emette alcun evento;
- `detector_decision`: `DETECTED`, `NOT_DETECTED`, `NOT_RUN`, `INELIGIBLE`;
- `adjudication_status`: `PENDING`, `ADJUDICATED`, `DISPUTED`, `UNAVAILABLE`.

Solo quando sono presenti sia le opportunità positive sia quelle negative si potranno calcolare TP, FP, TN, FN, precision, recall, specificity e F1. Gli eventi rilevati da soli consentono di studiare la risposta del mercato, ma non il tasso di falsi negativi né la precisione assoluta del riconoscimento. Un esito di mercato contrario non è un FP del detector.

### B. Risposta del mercato (market truth)

Risponde alla domanda: **che cosa ha fatto il mercato dopo la rilevazione?**

L'outcome è un record separato collegato a `event_id`; conserva sempre:
- status tecnico grezzo e classe comune della tassonomia;
- eventuale dettaglio diagnostico specifico dello scanner;
- direzione, prezzo di riferimento e istante della rilevazione;
- policy completa congelata, suo hash/ID, versione evaluator;
- orizzonte effettivo, barre utilizzate, istante di valutazione;
- sorgente, manifest/hash, copertura e qualità dei dati;
- tempi e percorso dell'evento, se l'evaluator li produce.

Le classi comuni descrivono la risposta del mercato: `CONFIRMATION`, `CONTRADICTION`, `NEUTRAL`, `AMBIGUOUS`, `PENDING`, `UNAVAILABLE`, `NOT_EVALUABLE`, `ERROR`. Il dettaglio specialistico (ad esempio `FALSE_BREAKOUT`, `FAILED_CONTINUATION`, `NO_FOLLOW_THROUGH`, `GAP_PARTIAL_FILL`, `GAP_FILLED`, `GAP_INVALIDATED`) non è inferito automaticamente dalla classe comune: richiede una regola esplicita, testata e versionata.

### C. Contesto (market context)

Risponde alla domanda: **in quali condizioni il rilevamento e la successiva risposta si sono verificati?**

Il contesto è uno snapshot point-in-time associato all'evento, non una descrizione ricostruita usando dati futuri. Le dimensioni canoniche previste sono:
- regime di mercato e regime del timeframe superiore;
- volatilità (misura e fascia), liquidità e volume relativo;
- sessione, fase della sessione e calendario/condizioni di mercato;
- trend/struttura, ampiezza, gap e distanza da livelli rilevanti;
- qualità/copertura dati e sorgente effettivamente utilizzata;
- concordanza o conflitto con gli altri scanner, limitatamente a osservazioni già disponibili allo stesso istante.

Ogni feature deve portare valore, unità, timestamp di osservazione, timeframe sorgente e versione del calcolo. Valori mancanti restano `UNKNOWN`/null con motivo: non si imputano silenziosamente a zero. Il contesto non modifica la classe dell'outcome; serve a segmentare e spiegare le prestazioni.

### D. Coorti statistiche e policy sperimentali

Ogni combinazione di policy completa + versione evaluator definisce una coorte distinta, identificata da hash canonico. Le policy includono almeno orizzonte, target, stop, fascia neutra, convenzione temporale e regole di risoluzione dei tocchi intrabar. La provenienza dati e la versione della tassonomia restano anch'esse tracciate.

Regole inderogabili:
1. Non aggregare percentuali, conteggi direzionali o intervalli di confidenza fra policy diverse.
2. Lo stesso `event_id` può avere più outcome, uno per ciascuna policy/evaluator; ogni esperimento resta isolato.
3. All'interno della stessa coorte si usa l'ultima valutazione valida per evento, mantenendo tutte le righe storiche append-only.
4. Un evento entra nel denominatore di una coorte solo se esiste una valutazione esplicita in quella coorte; non si generano pending artificiali copiando eventi valutati con altre policy.
5. Le viste aggregate senza una singola policy comune devono dichiarare il totale non disponibile (`overall: null`), non mostrare una media ingannevole.
6. Confronti fra policy sono ammessi come esperimenti paired: stessi eventi, listing, finestre e dati; i risultati restano affiancati e non fusi.

L'implementazione di `build_statistics` ora restituisce `policy_cohorts` separate per hash policy/evaluator. La vista piatta compatibile è esposta solo quando esiste una sola coorte; con più coorti `overall` è null. Il conteggio informativo minimo resta un filtro di prudenza, non una prova di significatività o capacità predittiva.

### E. Come MRC userà la matrice per indirizzare TOP

MRC non deve premiare lo scanner con il tasso grezzo più alto. Deve costruire evidenze condizionate e confrontabili:
- qualità del detector, quando esiste un protocollo indipendente;
- risposta del mercato per policy e orizzonte separati;
- stabilità per pattern, timeframe, listing e contesto;
- numerosità, copertura, intervalli di confidenza e quota di casi non valutabili;
- ridondanza/correlazione con altri scanner e contributo incrementale rispetto alla combinazione;
- robustezza temporale in walk-forward e fuori campione.

La futura unità di valutazione per TOP sarà quindi una **configurazione scanner × contesto × timeframe × policy**, non un semplice punteggio globale dello scanner. MRC dovrà poter spiegare perché una combinazione viene proposta, ridotta di priorità o esclusa e mostrare anche le condizioni in cui non ha dati sufficienti.

### F. Vincoli di integrità e governance

- Eventi, opportunità, adjudication e outcome sono append-only; correzioni solo tramite nuovi record di rettifica collegati all'originale.
- Nessun outcome può modificare retroattivamente le feature osservate.
- Niente look-ahead: tutte le feature di contesto devono essere disponibili all'istante dell'evento.
- Nessun falso positivo/negativo del detector senza reference label indipendente.
- Nessuna policy ottimizzata sul test set; versioni e parametri sono congelati prima del replay.
- Nessun indirizzamento live di TOP finché replay, test, controlli leakage e validazione out-of-sample non sono superati e autorizzati.

**Stato:** contratto concettuale fissato; la separazione delle coorti policy è implementata nel report statistico. Il protocollo indipendente delle opportunità/non-rilevazioni e lo snapshot strutturato del contesto restano da implementare prima di poter dichiarare misurata la qualità assoluta del detector.


## Specifica normativa di campionamento, reference engine e feature catalogue

Le decisioni architetturali sono state tradotte nella specifica tecnica e nei test di accettazione in [`docs/SCANNER_EVIDENCE_ACCEPTANCE_SPEC.md`](SCANNER_EVIDENCE_ACCEPTANCE_SPEC.md).

Decisioni fissate:
- campionamento sistematico ogni due barre chiuse, con fase 0/1 riproducibile per sessione e controlli casuali aggiuntivi sulle finestre fuori fase;
- probabilità di inclusione, seed, popolazione, sessione, metodo e pesi conservati per ogni opportunità;
- reference engine matematico indipendente, cieco rispetto all'output del detector e applicato sia a `DETECTED` sia a `NOT_DETECTED`;
- adjudication revisionabile append-only, senza regressioni che cancellino una decisione già adjudicata;
- catalogo centrale delle feature con unità, timeframe sorgente, versione formula, provenienza, freschezza e missingness esplicita;
- test di accettazione organizzati nei gruppi SAM, REF, CAT e INT.

**Stato:** la specifica è stata scritta e collegata alla presente architettura. Non significa che i nuovi componenti siano già implementati: generatore di campionamento, reference engine, catalogo versionato e relativi test eseguibili restano lavoro da completare. Nessuna raccolta ufficiale, addestramento MRC o modifica al routing TOP è autorizzata da questa specifica.
