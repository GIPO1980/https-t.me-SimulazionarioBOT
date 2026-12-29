# Scanner Evidence — specifica tecnica e criteri di accettazione

**Stato:** specifica normativa proposta per PR #79
**Versione:** 1.0.0
**Ambito iniziale:** CANDLE come pilota; contratto riutilizzabile dagli altri scanner
**Fuori ambito:** addestramento MRC, routing TOP, esecuzione live, modifiche al renderer, download massivi e deploy.

Questa specifica traduce le decisioni concordate in regole verificabili. I record già presenti in `scanner_evidence.py` sono una base, non una certificazione dell'intero protocollo. Le sezioni sotto definiscono ciò che l'implementazione deve garantire prima di raccogliere un campione destinato alla matrice storica.

## 1. Invarianti non negoziabili

1. L'unità primaria è `strumento/listing × scanner × timeframe × finestra chiusa`.
2. Ogni timeframe possiede una propria popolazione, pianificazione e registro.
3. Il campionamento non dipende dal risultato del detector, dal pattern atteso o dall'outcome futuro.
4. Detector, reference engine e valutatore della risposta del mercato sono componenti logicamente separati.
5. Il reference engine non riceve né può leggere la decisione del detector.
6. Il contesto è point-in-time: nessuna feature può essere successiva all'istante di osservazione.
7. Eventi, opportunità, adjudication, snapshot e manifest sono append-only. Una correzione è un nuovo record collegato, mai una riscrittura.
8. Le statistiche di qualità del detector e quelle di risposta del mercato non si fondono.
9. Nessuna metrica viene considerata certificata finché copertura, etichette, provenienza e test non sono verificati.
10. Nessun dato di questa matrice addestra MRC o modifica TOP in questa fase.

## 2. Opportunity Registry e disegno di campionamento

### 2.1 Popolazione eleggibile

Per ogni listing, scanner e timeframe si costruisce una sequenza cronologica di finestre candidate corrispondenti alle barre del timeframe. L'identità della finestra è la chiusura UTC della barra, insieme all'identità completa del listing e al manifest dei dati.

Una finestra entra nel frame di campionamento se:
- la barra è effettivamente chiusa;
- listing, venue/provider, simbolo e timeframe sono risolti;
- la finestra appartiene alla sessione/calendario dichiarati;
- esiste un riferimento immutabile ai dati OHLCV ricevuti.

La qualità o sufficienza dei dati per eseguire un particolare detector/reference protocol viene valutata dopo la selezione. Una finestra selezionata ma non valutabile resta registrata come `INELIGIBLE` con motivo: non si elimina silenziosamente dal frame e non si sposta l'ordinale per favorire finestre più comode.

Le barre in formazione non sono opportunità. Le finestre di sessioni diverse non vengono concatenate per determinare la fase sistematica.

### 2.2 Campionamento sistematico ogni due barre

Il campionamento sistematico seleziona una barra ogni due, con fase 0/1 determinata in modo pseudo-casuale e riproducibile per ogni sessione. La fase viene congelata nel manifest del campionamento prima di conoscere i risultati dei detector.

- `systematic_interval_bars = 2` (fisso nella versione 1).
- `systematic_phase ∈ {0,1}` (derivata dal seed/sessione).
- L'ordinale è calcolato sulle barre candidate cronologiche della singola sessione, non sui soli casi validi del detector.
- La selezione è indipendente dai valori OHLCV e dalle decisioni scanner.

La fase casuale evita che una scelta fissa (ad esempio sempre la prima barra) introduca una distorsione sistematica. Il seed e la funzione di derivazione devono essere congelati e documentati.

### 2.3 Controlli casuali aggiuntivi

I controlli casuali vengono estratti uniformemente senza reinserimento fra le finestre candidate non selezionate dal campionamento sistematico. Il numero o la frazione di controlli è un parametro obbligatorio della configurazione del run: non si introduce una percentuale implicita o un default arbitrario.

La selezione casuale deve essere riproducibile mediante ranking deterministico SHA-256 (o algoritmo equivalente versionato) di:
`sampling_seed + population_id + session_id + window_id`.

Il campione casuale non deve essere scelto dopo aver osservato i segnali o gli outcome. Non si aggiungono controlli manuali al campione casuale: eventuali casi di approfondimento hanno una classe di campionamento distinta e non entrano automaticamente nelle stime del campione probabilistico.

### 2.4 Probabilità di inclusione e pesi

Sia `s` la classe di parità dell'ordinale nella sessione (pari/dispari), `N_s` il numero di finestre candidate in quella classe e `k` il numero configurato di controlli casuali estratti dal sottoinsieme fuori fase. Si definisce `q_s = min(k, N_s) / N_s` (0 se k=0; 1 se tutte le finestre della classe vengono incluse).

Con fase sistematica casuale 0/1, una finestra della classe `s` è selezionata sistematicamente con probabilità 0,5; nell'altra fase appartiene al sottoinsieme fuori fase e viene estratta casualmente con probabilità `q_s`. La sua probabilità marginale di inclusione è quindi:

`pi_s = 0.5 + 0.5 * q_s`.

Il valore è calcolato per classe di parità: con un numero dispari di barre, le due classi possono avere numerosità differenti e non si deve usare un unico q medio. Ogni opportunità campionata conserva il proprio `sampling_probability = pi_s` e `sampling_weight = 1/pi_s`. Il record conserva inoltre il metodo realizzato (`SYSTEMATIC` o `RANDOM_CONTROL`), la fase effettiva, le numerosità delle due classi, il numero di controlli estratti, il seed e la versione dell'algoritmo.

Le stime descrittive non ponderate del campione e le stime ponderate rispetto al frame devono essere esposte separatamente. Le finestre di approfondimento non hanno probabilità di inclusione definita e non possono essere aggregate alle stime probabilistiche.

### 2.5 Stati dell'opportunità

- `DETECTED`: il detector è stato eseguito e ha emesso almeno un evento; deve essere collegato all'evento immutabile.
- `NOT_DETECTED`: il detector è stato eseguito correttamente e non ha emesso eventi.
- `NOT_RUN`: la finestra era selezionata ma l'esecuzione non è avvenuta; motivo obbligatorio.
- `INELIGIBLE`: la finestra era selezionata ma non soddisfaceva i requisiti dati/protocollo; motivo obbligatorio.

Se un detector può produrre più pattern sulla stessa finestra, l'opportunità resta una sola per scanner/listing/timeframe/window/configurazione. Gli eventi rilevati sono collegati come insieme deterministico di event ID, oppure attraverso una relazione figlia; non si duplicano opportunità per ogni pattern. Il modello attuale a singolo `event_id` dovrà essere esteso senza rompere la compatibilità dei record già persistiti.

Per `NOT_RUN` e `INELIGIBLE` il motivo è obbligatorio e controllato da un vocabolario versionato. Non sono mai convertiti in `NOT_DETECTED`.

### 2.6 Identità e campi obbligatori

Oltre ai campi già presenti, ogni opportunità deve conservare almeno:

- `opportunity_id`, `population_id`, `sampling_run_id`;
- `scanner_id`, `listing_id`, `timeframe`, `window_close_time`;
- `scanner_version`, `config_sha256`, `data_manifest_sha256`;
- `detector_decision`, `event_ids` (o relazione compatibile), `reason_code`;
- `sampling_method`, `sampling_algorithm_version`;
- `sampling_seed_id`, `systematic_interval_bars`, `systematic_phase`;
- `sampling_probability`, `sampling_weight`;
- `population_size`, `offcycle_population_size`, `random_control_count`;
- `session_id`, `bar_ordinal`, `recorded_at`.

L'identità dell'opportunità deve includere la popolazione e la finestra, ma non deve cambiare se un tentativo di append ripete lo stesso record. Una decisione diversa sulla stessa opportunità è un conflitto immutabile; una correzione richiede un record di rettifica collegato.

## 3. Reference Engine indipendente

### 3.1 Scopo e separazione

Il reference engine stabilisce se la figura/evento definito dal protocollo era presente nella finestra. Non valuta se il movimento successivo sia stato profittevole e non usa gli outcome per etichettare il detector.

Deve essere un'implementazione separata dal detector, con:
- protocollo matematico documentato e versionato;
- codice e test indipendenti;
- hash delle regole/configurazione;
- fixture sintetiche positive, negative e di confine;
- evidenza OHLCV immutabile e manifest di input;
- output riproducibile.

Il reference engine riceve listing, timeframe, finestra, barre chiuse e manifest. Non riceve `detector_decision`, `event_id`, score, pattern rilevati o output scanner. Il contratto API deve rendere impossibile o rifiutare questi campi.

### 3.2 Applicazione alle finestre

Il reference engine viene eseguito su tutte le opportunità valutabili, sia `DETECTED` sia `NOT_DETECTED`, incluse le finestre di controllo casuale. Non può essere eseguito soltanto sui segnali positivi.

Le etichette sono:
- `PRESENT`: le condizioni del protocollo sono soddisfatte;
- `ABSENT`: le condizioni non sono soddisfatte;
- `UNRESOLVED`: caso non decidibile con le regole congelate; richiede adjudication;
- `UNAVAILABLE`: dati/provenienza insufficienti.

Solo `PRESENT` e `ABSENT`, dopo adjudication completata, alimentano la matrice di confusione. `UNRESOLVED`, `DISPUTED`, `PENDING` e `UNAVAILABLE` restano fuori dal denominatore e vengono riportati.

### 3.3 Definizione dei pattern

Il protocollo deve distinguere:
1. geometria della figura;
2. contesto necessario per assegnare il nome/classificazione (ad esempio trend precedente);
3. eventuali conferme successive.

Le conferme successive non possono essere usate per decidere retroattivamente se la geometria era presente alla chiusura della finestra. Se un pattern per definizione richiede più barre, tutte le barre devono essere chiuse entro l'istante di osservazione.

Per CANDLE si parte esclusivamente dai pattern effettivamente presenti nel catalogo verificato del detector. Ogni definizione di riferimento deve essere esplicita su rapporti, soglie, tolleranze, trend lookback, ATR/volume richiesti e convenzione temporale. Non si dichiara completa la famiglia CANDLE finché l'inventario del detector e quello del reference protocol non sono confrontati voce per voce.

### 3.4 Adjudication

I casi `UNRESOLVED` e i disaccordi sono inviati a una procedura indipendente. L'adjudicator non deve vedere la decisione del detector prima di assegnare la label. Ogni decisione conserva protocollo/versione, evidenza, manifest, identità dell'adjudicator o processo, motivazione, timestamp e collegamento all'eventuale decisione contestata.

Le transizioni non possono cancellare una decisione precedente. Una nuova adjudication è una nuova revisione collegata alla precedente; una revisione `PENDING` non può far regredire una decisione `ADJUDICATED`. La risoluzione di una contestazione deve indicare esplicitamente quale revisione sostituisce e perché.

### 3.5 Metriche

TP/FP/TN/FN vengono calcolati soltanto su opportunità:
- campionate secondo un disegno identificato;
- con detector effettivamente eseguito (`DETECTED` o `NOT_DETECTED`);
- con reference label finale `PRESENT` o `ABSENT`;
- con protocollo, manifest e adjudication verificati.

Devono essere mostrate sia le metriche sul campione osservato sia, quando il disegno lo consente, le stime ponderate con `sampling_weight`. Non si calcola una metrica se il suo denominatore è zero. Si mostrano sempre copertura, casi esclusi e conteggi grezzi. Le metriche ponderate non sostituiscono i conteggi della matrice.

## 4. Catalogo centrale delle feature

### 4.1 Contratto di ogni feature

Ogni feature è definita una sola volta nel catalogo centrale e identificata da un `feature_id` stabile. Ogni valore osservato conserva:

- `feature_id`, `catalogue_version`;
- `value` (numero finito, stringa categoriale o null);
- `unit` e `value_type`;
- `observed_at` UTC e `as_of` dello snapshot;
- `source_id` e riferimento al manifest dati;
- `source_timeframe` e timeframe dell'evento;
- `calculation_version` e parametri/hash della formula;
- `status` e `missing_reason` se il valore è null;
- `staleness_seconds` quando la feature non è calcolata sulla barra dell'evento.

Un valore numerico deve essere finito. Le unità sono obbligatorie e canoniche (ad esempio `EUR`, `percent`, `ratio`, `shares`, `index_points`, `bars`, `category`). Non si confrontano valori con unità o formule differenti come se fossero la stessa feature.

### 4.2 Nucleo comune iniziale

Il catalogo iniziale comprende queste famiglie; le formule e i parametri esatti devono essere congelati nel file di catalogo prima della raccolta ufficiale:

| Famiglia | Feature candidate | Unità/valore |
|---|---|---|
| Trend | EMA 20/50/200 | valuta del listing |
| Trend | distanza prezzo/EMA | percent |
| Trend | pendenza EMA normalizzata | percent per barra |
| Momentum | RSI 14 (Wilder) | punti, 0–100 |
| Momentum | ADX 14 (Wilder) | punti, 0–100 |
| Volatilità | ATR 14 (Wilder) | valuta del listing |
| Volatilità | ATR/prezzo | percent |
| Volatilità | Bollinger width (20, 2) | percent |
| Volume | volume barra | unità provider |
| Volume | volume relativo vs media precedente 20 barre | ratio |
| Struttura | range barra / close precedente | percent |
| Struttura | posizione close nel range | ratio 0–1 |
| Struttura | gap vs close precedente | percent |
| Regime | regime direzionale | categoria versionata |
| Regime | regime volatilità | categoria versionata |

Le feature specialistiche vengono aggiunte con namespace/famiglia e definizione propria, ma devono rispettare lo stesso contratto. Nessuno scanner può ridefinire localmente un feature_id comune.

Ogni feature multi-timeframe è una distinta osservazione con timeframe sorgente esplicito: ad esempio `RSI_14@15m`, `RSI_14@1h`, `RSI_14@1d`. Il catalogo non deve ridurre questi valori a un unico campo RSI.

### 4.3 Regole di missingness e freschezza

Valori mancanti restano null e richiedono un codice esplicito, almeno:
- `INSUFFICIENT_HISTORY`;
- `SOURCE_UNAVAILABLE`;
- `SOURCE_UNVERIFIED`;
- `NOT_APPLICABLE`;
- `CALCULATION_ERROR`;
- `STALE_VALUE`;
- `MISSING_INPUT`.

Non è consentito:
- sostituire null con zero;
- forward-fill implicito;
- usare un dato futuro;
- riutilizzare un valore vecchio senza dichiarare timestamp e staleness;
- convertire un errore di calcolo in un valore neutro.

Le soglie di freschezza sono definite per feature e timeframe nel catalogo. Se il valore supera la soglia, lo stato diventa `STALE` e il valore non può essere trattato come feature valida; il dato originale può essere conservato per audit.

`NOT_APPLICABLE` è distinto da `SOURCE_UNAVAILABLE`: il primo significa che la feature non ha significato per quel listing/scanner; il secondo che sarebbe applicabile ma non è stata ottenuta.

### 4.4 Snapshot point-in-time

Per ogni evento, `as_of` coincide con l'istante di chiusura dell'evento. Ogni feature deve avere `observed_at <= as_of`; per le feature basate su barre, la barra sorgente deve essere chiusa entro `as_of`. Un valore con timestamp futuro è rifiutato, non semplicemente marcato mancante.

Lo snapshot conserva il catalogo/versione e l'hash del set completo di feature, incluse le feature mancanti. Questo rende distinguibili una feature non calcolata, una feature non applicabile e una feature omessa per errore.

## 5. Relazioni e persistenza

I registri restano distinti e collegati da ID immutabili:

- `opportunity` → una finestra campionata;
- `event` → zero o più eventi del detector collegati all'opportunità;
- `reference_result` → risultato del reference engine per la stessa opportunità;
- `adjudication` → revisione indipendente del risultato di riferimento;
- `context_snapshot` → feature point-in-time collegate all'evento/opportunità;
- `market_outcome` → risposta futura del mercato, collegata all'evento e alla policy.

Il reference result non deve essere scritto come outcome di mercato. Le correzioni sono nuove revisioni append-only. Le viste statistiche sono derivate e rigenerabili dai record originali.

## 6. Test di accettazione obbligatori

I test seguenti sono gate di accettazione, non esempi facoltativi.

### SAM — Sampling

- **SAM-001 Closed bars only:** una barra in formazione non viene mai selezionata.
- **SAM-002 Two-bar cadence:** ogni sessione seleziona esattamente una barra ogni due secondo la fase congelata.
- **SAM-003 Session isolation:** il cambio sessione ricalcola l'ordinale/fase e non trascina il residuo dalla sessione precedente.
- **SAM-004 Reproducibility:** stesso frame, seed e configurazione producono gli stessi opportunity ID e lo stesso campione.
- **SAM-005 Seed sensitivity:** un seed diverso può cambiare fase/controlli ma non altera il frame eleggibile.
- **SAM-006 Random controls:** estrazione uniforme senza reinserimento solo dalle finestre fuori fase; nessun duplicato sistematico.
- **SAM-007 Inclusion probability:** `pi = 0.5 + 0.5*q` è calcolata correttamente, con casi limite q=0 e q=1.
- **SAM-008 Audit metadata:** ogni record conserva popolazione, sessione, ordinale, seed, fase, metodo, versione, numerosità, probabilità e peso.
- **SAM-009 Decision blindness:** modificare il risultato del detector non cambia la selezione delle finestre.
- **SAM-010 State distinction:** NOT_RUN e INELIGIBLE non diventano NOT_DETECTED e richiedono motivo.
- **SAM-011 No look-ahead:** nessuna barra successiva alla chiusura della finestra entra nel frame o nel manifest di input.
- **SAM-012 Stable identity:** stesso opportunity ID con decisione diversa produce conflitto immutabile, non sovrascrittura.

### REF — Reference Engine e adjudication

- **REF-001 Blind interface:** l'API rifiuta detector_decision, event_id, score e output scanner come input.
- **REF-002 All sampled windows:** il reference engine gira su DETECTED e NOT_DETECTED, non soltanto sui rilevamenti.
- **REF-003 Synthetic positive fixtures:** fixture costruite per ciascuna regola soddisfano la definizione attesa.
- **REF-004 Synthetic negative fixtures:** quasi-pattern e casi fuori soglia sono classificati ABSENT.
- **REF-005 Boundary fixtures:** valori esattamente sulle soglie rispettano la convenzione documentata.
- **REF-006 No future bars:** l'aggiunta di barre successive ad as_of non cambia il risultato della finestra.
- **REF-007 Determinism:** stessi input, protocollo e versione producono lo stesso risultato/hash.
- **REF-008 Protocol freeze:** modificare formula/config crea una nuova versione/hash; non modifica risultati preesistenti.
- **REF-009 Unresolved handling:** casi non decidibili restano UNRESOLVED/DISPUTED e non vengono forzati in PRESENT/ABSENT.
- **REF-010 Independent evidence:** adjudication finale richiede protocollo versionato, evidence ID, manifest valido e timestamp.
- **REF-011 Monotonic revisions:** una revisione PENDING non può cancellare una ADJUDICATED; ogni rettifica è collegata alla revisione precedente.
- **REF-012 Confusion matrix:** TP/FP/TN/FN sono corretti; NOT_RUN, INELIGIBLE, UNRESOLVED e UNAVAILABLE sono esclusi e conteggiati separatamente.
- **REF-013 Weighted estimates:** metriche ponderate usano sampling_weight e sono distinte dai conteggi/metriche non ponderati.
- **REF-014 No circular labels:** nessuna regola del reference engine importa o richiama il detector.

### CAT — Feature Catalogue

- **CAT-001 Registry:** ogni feature_id usato esiste nel catalogo/versione dichiarata.
- **CAT-002 Canonical units:** unità e value_type corrispondono alla definizione.
- **CAT-003 Formula provenance:** calculation_version e parametri/hash sono obbligatori.
- **CAT-004 Timeframe provenance:** ogni feature dichiara il timeframe sorgente effettivo.
- **CAT-005 Point-in-time:** observed_at > as_of viene rifiutato.
- **CAT-006 Closed source bars:** una feature calcolata da barra non chiusa viene rifiutata.
- **CAT-007 Missing reason:** null senza missing_reason è rifiutato.
- **CAT-008 No zero imputation:** missing non viene trasformato in zero.
- **CAT-009 No silent carry-forward:** un valore precedente richiede timestamp, staleness e regola esplicita.
- **CAT-010 Stale gate:** oltre la soglia del catalogo la feature è STALE e non valida per statistiche.
- **CAT-011 Not applicable:** NOT_APPLICABLE è distinto da SOURCE_UNAVAILABLE.
- **CAT-012 Finite values:** NaN e ±Inf sono rifiutati.
- **CAT-013 Stable snapshot:** stesso evento/as_of/catalogue version produce identità stabile; variazioni sotto la stessa versione sono conflitti.
- **CAT-014 Complete snapshot:** feature mancanti previste dal catalogo sono registrate esplicitamente, non omesse.

### INT — Integrità trasversale

- **INT-001 Append-only:** nessun record storico viene modificato o eliminato.
- **INT-002 Hash chain:** alterazione, riordino o troncamento vengono rilevati.
- **INT-003 Cross-link:** ogni event/opportunity/reference/context/outcome collegato esiste e ha identità coerente.
- **INT-004 Independent planes:** detector truth, market truth e context restano distinti.
- **INT-005 Policy separation:** outcome di policy diverse non vengono aggregati nella stessa coorte.
- **INT-006 Rebuild:** viste statistiche ricostruite dai record append-only producono lo stesso risultato.
- **INT-007 No MRC/TOP wiring:** nessun test o modulo attiva training, pesi, ranking o routing operativo.

## 7. Gate prima della raccolta ufficiale

La raccolta ufficiale non parte finché non sono soddisfatti tutti i punti:

1. sampling algorithm e configurazione del controllo casuale definiti e versionati;
2. reference protocol CANDLE confrontato voce per voce con il catalogo effettivo del detector;
3. fixture positive/negative/boundary approvate;
4. feature catalogue iniziale congelato, con unità, formule, timeframe e freshness;
5. migrazione compatibile con i record già presenti e nessuna riscrittura del ledger;
6. test SAM/REF/CAT/INT eseguiti localmente e in CI con esito verificabile;
7. replay di prova su un campione limitato, con audit dei casi mancanti e dei duplicati.

Fino a quel momento i moduli possono essere sviluppati e testati su fixture sintetiche, ma nessuna matrice è dichiarata certificata e nessun dato è usato per addestrare MRC.

## 8. Gap rispetto al codice attuale in PR #79

La base corrente include `scanner_evidence.py` con opportunità, adjudication e context snapshot. Prima di dichiarare soddisfatta questa specifica occorre ancora:

- implementare il generatore del campionamento sistematico/random e i relativi metadati/probabilità;
- estendere l'opportunità per gestire più eventi nella stessa finestra senza duplicare l'opportunità;
- implementare il reference engine indipendente e il registro dei suoi risultati;
- rendere monotone e revisionabili le adjudication, con timestamp/ID validati e senza regressioni di stato;
- introdurre un catalogo centrale versionato e validazione delle feature contro il catalogo;
- applicare soglie di freschezza e distinguere valore stale da valore valido;
- aggiungere test SAM/REF/CAT/INT e integrarli nel quality workflow;
- eseguire realmente i test in un ambiente verificabile. L'esistenza del workflow o dei test non equivale a test superati.

**Stato della specifica:** definita per revisione. **Stato dell'implementazione:** parziale; nessuna certificazione di test o di raccolta dati.
