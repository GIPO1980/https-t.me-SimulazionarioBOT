# Market Fabric — specifica operativa unica

**Stato:** perimetro e contratto approvati; implementazione e popolamento MEGA NON certificati.
**Archivio obbligatorio:** `mega:DATA/SIMULAZIONARIO_EVIDENZE_CERTIFICATE`
**Ambito:** catalogo completo, acquisizione e ricerca catalizzatori, MRC, SCANNERTAB, pattern /CANDELE e valutazione di tutti i comandi produttori di segnali.

Questa direttiva sostituisce le precedenti definizioni incompatibili di universo, catalogo, pipeline e viste operative. Le evidenze già acquisite restano immutabili: le nuove versioni sostituiscono le viste operative precedenti, senza alterare i record sorgente o gli outcome già certificati.

## 1. Obiettivo e livelli

Costruire un'infrastruttura unica, verificabile e append-only dalla quale gli scanner SIMULazionario leggano evidenze condivise già acquisite ed elaborate.

1. **MEGA:** archivio persistente, immutabile e verificabile.
2. **CATALOG:** universo strumenti, emittenti, strumenti, listing, appartenenze e validità temporali.
3. **MRC_KNOWLEDGE:** eventi/catalizzatori, ipotesi, segnali, outcome, errori, casi irrisolti, statistiche e apprendimento.
4. **SCANNERTAB:** viste aggregate versionate, certificate e veloci, prioritarie per i pattern /CANDELE statisticamente validati e con percentuali di successo/fallimento per ogni comando.
5. **Scanner SIMULazionario:** consumano le evidenze comuni e aggiungono soltanto il contesto intraday del giorno di esecuzione, quando richiesto.

M1 è acquisito/servito on-demand per i comandi: non creare un archivio statico generalizzato di tutte le barre M1, salvo eccezione motivata, autorizzata e dichiarata.

## 2. Universo strumenti vincolante

Il catalogo deve essere costruito e mantenuto dal sistema; non può dipendere soltanto da watchlist o file di configurazione già esistenti.

### 2.1 Indici e volatilità
- Indici ricavabili dagli universi e listini azionari qui elencati.
- VIX.
- Conservare identificativo provider/mercato, valuta, fonte e copertura effettiva per ogni indice.

### 2.2 Materie prime
- Per ogni materia prima fa fede l'ultimo future effettivamente sottostante e negoziabile, non un ticker generico della commodity.
- Registrare borsa, codice contratto, sottostante, scadenza, valuta, unità, fonte, timestamp di verifica e regola di continuità/rollover.
- Non concatenare contratti o dedurre la scadenza senza evidenza. Contratti scaduti o non verificati non sono presentati come attivi.

### 2.3 Italia
- **FTSE MIB: 40 componenti.**
- **FTSE Italia Mid Cap: 60 componenti.**
- Totale atteso: **100 componenti**, verificati su composizioni ufficiali con data di validità.
- Le appartenenze a entrambi gli indici o ad altri universi sono relazioni distinte; non duplicano l'identità canonica dello stesso listing.

### 2.4 Stati Uniti
- Intero universo delle società quotate sul **NASDAQ**, non soltanto NASDAQ-100.
- Tutti i componenti dello **S&P 500**.
- Una selezione dei componenti del **Dow Jones**, evitando duplicazioni inutili rispetto agli altri universi. La selezione deve essere esplicita, motivata, versionata e verificabile; non inventare componenti.
- La presenza dello stesso titolo in più indici/universi produce più relazioni di appartenenza, non copie dello stesso listing.

### 2.5 Germania e VORVEL
- Titoli del DAX.
- Azioni e ADR sottostanti a strumenti **VORVEL a leva fissa emessi esclusivamente da FinecoBank**.
- Escludere strumenti di altri emittenti, certificati non VORVEL e sottostanti non verificati.
- Conservare ISIN/codice del certificato, emittente, sottostante effettivo, classe di titolo e fonte ufficiale che documenta la relazione.

## 3. Identità, ADR, quotazioni multiple e cambi ticker

Non confondere emittente, titolo e singola quotazione.

- **issuer_id:** società/emittente.
- **instrument_id:** azione ordinaria, ADR, classe o contratto specifico.
- **listing_id:** singola quotazione su una determinata piazza.
- Una stessa azione può avere più listing: ciascuno conserva ticker, MIC/mercato, valuta, orari, identificativo nativo e fonte.
- ADR e azione ordinaria sono strumenti distinti collegati da una relazione esplicita; non fonderli per nome o società.
- Deduplicare le identità, non le quotazioni utili alla continuità oraria.
- Priorità alla quotazione ufficiale/primaria di riferimento; mantenere in parallelo le altre piazze quando il titolo è quotato anche su Borsa Italiana o su mercati diversi.
- **Prysmian:** applicare la regola della quotazione ufficiale prioritaria e mantenere le eventuali quotazioni secondarie come listing distinti, senza doppio conteggio dell'emittente.
- **Stellantis:** continuità richiesta dal **18 gennaio 2021**. Non inserire FCA come se fosse Stellantis e non retrodatare l'identità Stellantis. Rappresentare correttamente l'evento societario e l'inizio della serie dal 2021-01-18; eventuali serie predecessore restano entità/strumenti separati collegati solo da una relazione documentata.
- **SpaceX:** un solo emittente e un solo strumento/ISIN `US84615Q1031`, con due listing effettivamente monitorati: (1) **NASDAQ**, ticker `SPCX`, valuta USD; (2) **Borsa Italiana – Global Equity Market**, ticker `1SPCX`, valuta EUR. I due listing devono avere `listing_id` distinti e alimentare due flussi di mercato e due serie storiche separate, ciascuno con ticker, mercato/MIC, valuta, fonte, timestamp e copertura propri. La condivisione dell'ISIN non autorizza a fondere o scartare uno dei listing; l'emittente/strumento SpaceX si conta una sola volta nel totale del campione. Conservare il ticker storico come alias con validità temporale, senza creare un secondo emittente o strumento per un semplice cambio ticker.
- Per ogni cambio ticker/denominazione/successione conservare vecchio e nuovo simbolo, strumento, listing, mercato, ISIN quando disponibile, data effettiva, fonte e relazione. Mai sovrascrivere il simbolo storico.

Campi minimi: `issuer_id`, `instrument_id`, `listing_id`, nome, ticker, ISIN se disponibile, MIC, exchange, currency, instrument_type, provider_native_id, source_name, source_url, active_status, membership, valid_from, valid_to, verified_at, quality_status e relazioni.

## 4. MEGA: struttura, immutabilità e pubblicazione

Radice obbligatoria: `mega:DATA/SIMULAZIONARIO_EVIDENZE_CERTIFICATE`.

Aree logiche:
- `CATALOG/`
- `MRC_KNOWLEDGE/`
- `SCANNERTAB/`
- `manifests/`

Il publisher deve prima verificare l'esistenza e il contenuto remoto. Non creare directory alla cieca; creare soltanto directory mancanti previste dal contratto e documentare l'operazione. Non usare mai operazioni di sincronizzazione con semantica distruttiva.

Regole inderogabili:
- append-only: nessuna cancellazione o riscrittura di record/part già pubblicati;
- nuove versioni immutabili per cataloghi e viste operative, mantenendo lo storico;
- SHA-256, dimensioni, conteggio record, schema/versione, intervallo temporale, provenienza e run_id;
- deduplicazione idempotente con chiavi deterministiche; fonti differenti restano tracciate;
- checkpoint persistenti e ripresa dopo interruzioni;
- staging locale → validazione → upload → read-back da MEGA → verifica hash/contenuto → manifest;
- manifest solo dopo verifica degli oggetti referenziati;
- nessuna credenziale, cookie o token nei log;
- nessun servizio, abbonamento o credito a pagamento obbligatorio.


## 4.1 Avanzamento operativo obbligatorio

Ogni lotto deve mostrare un indicatore aggiornato almeno ogni 2 secondi, senza richiedere l'apertura manuale di rapporti.

Per ogni fase e per ogni oggetto visualizzare:
- fase corrente, oggetto corrente e conteggio completati/totali;
- record acquisiti, byte prodotti e durata dell'acquisizione;
- byte caricati, percentuale, velocità media e durata dell'upload;
- avanzamento della rilettura remota, byte verificati, velocità e durata;
- tempo trascorso dall'ultimo avanzamento effettivo;
- retry, timeout, errori di rete e codici di uscita;
- checkpoint raggiunto e punto esatto da cui riprendere.

Stati obbligatori:
- **IN CORSO:** attività con avanzamento rilevabile;
- **ATTESA:** nessun avanzamento per l'intervallo di soglia configurato, processo ancora attivo;
- **BLOCCATO:** timeout operativo superato, processo terminato in errore o impossibilità verificata di proseguire;
- **COMPLETATO:** oggetto caricato e riletto da MEGA con dimensione, contenuto e SHA-256 corrispondenti.

I retry devono essere idempotenti e non creare duplicati. La ripresa usa checkpoint persistenti. Il manifest del lotto può essere pubblicato soltanto quando tutti gli oggetti previsti hanno superato la verifica remota. La sola conclusione dell'upload non equivale a completamento.

## 5. Acquisizione prezzi, indicatori e fonti

- `tradingview-sdk==0.5.0`: adapter isolato per modello streaming/aggiornamento; verificare disponibilità, ritardo, autenticazione, limiti e termini.
- `tradingview-api-python`: adapter secondario opzionale, non obbligatorio.
- `tradingview-ta`: indicatori/BANDS precompilati dove supportati; non è un motore decisionale né una certificazione MRC.
- Ogni provider deve dichiarare mercato, listing, timeframe, valuta, timestamp, ritardo noto, copertura, qualità e limiti.
- Dati non disponibili o non legalmente utilizzabili sono marcati UNAVAILABLE, senza sostituzioni silenziose.
- Nessun prezzo, barra, componente, ticker, contratto future o outcome può essere inventato.

## 6. Ricerca automatizzata di catalizzatori

Implementare una pipeline periodica e riprendibile di ricerca Internet, con adapter separati e stato per ciascuna fonte. Priorità a fonti primarie e ufficiali:
- SEC EDGAR: filing, submissions e dati XBRL per emittenti USA, nel rispetto delle policy di accesso e dei limiti;
- Consob e sistemi di stoccaggio autorizzati: comunicazioni regolamentate e informazioni privilegiate;
- Borsa Italiana: comunicazioni, calendari societari, corporate actions e dati ufficiali accessibili;
- Euronext: avvisi di mercato, corporate actions, sospensioni, listing/delisting e calendari;
- Nasdaq: calendari societari/earnings e informazioni ufficiali disponibili;
- siti Investor Relations degli emittenti e comunicati ufficiali;
- altre fonti qualificate solo se provenienza, accessibilità e affidabilità sono verificabili.

Non assumere che una pagina web sia completa o che un calendario stimi una data certa. Distinguere date ufficiali, stime e indiscrezioni.

Ogni catalizzatore registra almeno:
`event_id`, issuer/instrument/listing collegati, categoria, titolo, sintesi neutrale, source_name, source_url, source_record_id, published_at, available_at/known_at, event_time, timezone originale, retrieved_at, source_sha256, verification_status, confidence/quality, conferme/contraddizioni, impatto atteso solo se esplicitamente classificato come ipotesi, stato e motivazione.
- Stati separati: LEAD/UNVERIFIED, VERIFIED, CONTRADICTED, EXPIRED, UNRESOLVED.
- Non trasformare una notizia non verificata in fatto.
- Conservare pubblicazione e prima disponibilità: i test storici point-in-time possono usare solo informazioni conoscibili al momento della decisione.
- Deduplicare per evento e fonte senza cancellare fonti indipendenti.
- Ricerca incrementale con checkpoint, retry/backoff, rate limit, cache e report degli endpoint non accessibili.
- Nessun provider commerciale/paid è prerequisito.

## 7. MRC: memoria, previsione e apprendimento

MRC collega indici, universi, emittenti, strumenti, listing, prezzi, eventi e catalizzatori nel tempo. Registra:
- ipotesi e previsioni con timestamp decisionale e condizioni iniziali;
- command_id/version, algorithm_id/version, signal_id, direzione, timeframe, orizzonte;
- input record IDs e hash, feature, regole, conferme e invalidazioni preregistrate;
- outcome, timestamp/prezzo di verifica, criterio, errore e ragione;
- casi pending/unresolved, dati mancanti e risultati nulli;
- statistiche con numeratore, denominatore, periodo e campione.

Valutare successi, fallimenti, falsi positivi e falsi negativi; rilevare deterioramento e regime shift. Usare finestre cronologiche separate train/validation/test e walk-forward, senza leakage e senza utilizzare outcome futuri nella costruzione delle regole. Campione insufficiente = INCONCLUSIVE, mai PROMOTED. Conservare anche evidenze contrarie.

## 8. Priorità /CANDELE e schede pattern

SCANNERTAB deve dare **rilevanza prioritaria all'identificazione corretta dei pattern /CANDELE che hanno dimostrato efficacia sugli outcome**, non al semplice numero di rilevazioni.

Ogni rilevazione genera un'ipotesi, non una certificazione:
- comando/versione del riconoscitore;
- strumento/listing, mercato, timeframe e timestamp;
- pattern candidato, direzione, sequenza/parametri delle candele;
- trend/regime, volatilità, volume, livelli e condizioni iniziali quando disponibili;
- criteri preregistrati di conferma, target, invalidazione e orizzonte;
- riferimenti/hash delle barre/input, provenienza e qualità;
- stato CANDIDATE, CONFIRMED, FAILED, INVALIDATED, EXPIRED, UNRESOLVED o PENDING secondo semantica versionata.

MRC certifica l'outcome solo a maturazione dell'orizzonte con regole preregistrate:
- SUCCESS se il criterio di successo si verifica entro l'orizzonte;
- FAILURE se si verifica il criterio di fallimento/invalidazione;
- PENDING finché l'orizzonte non matura;
- UNRESOLVED se i dati non consentono conclusione.
I casi non maturi/irrisolti non entrano nel denominatore dei tassi.

Per ogni pattern misurare:
- successo = successi / casi maturi classificabili;
- fallimento = fallimenti / casi maturi classificabili;
- falsi positivi secondo definizione versionata;
- quota pending/unresolved, copertura e numerosità;
- segmentazione per timeframe, regime, direzione, contesto e strumento quando il campione lo consente.

Non aggregare segmenti incompatibili. Un pattern riconosciuto visivamente non è automaticamente affidabile statisticamente. Campioni insufficienti restano INCONCLUSIVE.

Per ogni pattern statisticamente validato creare una scheda descrittiva destinata ai futuri segnali del Bot: nome/alias/versione, geometria e sequenza delle candele, ruolo di corpi/ombre/massimi/minimi, contesto favorevole e sfavorevole, conferma, invalidazione, orizzonte, metriche e campione, esempi storici verificati. Immagini e diagrammi devono derivare da barre storiche reali, citare i record sorgente e distinguere esempi reali da schemi illustrativi. Vietate figure o prezzi inventati.

## 9. Registro universale e tassi di fallimento di tutti i comandi

Ogni comando/scanner che produce segnali o classificazioni deve scrivere un record con:
`command_id`, `command_version`, `signal_id`, instrument/listing, timestamp, condizioni iniziali, direzione, timeframe, criteri di conferma/invalidazione, target/orizzonte, input IDs e hash.

Alla maturazione registrare SUCCESS, FAILURE, FALSE_POSITIVE, INVALIDATED o UNRESOLVED con definizioni specifiche e preregistrate. SCANNERTAB espone per **ogni comando e versione** percentuale di successo e percentuale di fallimento, numeratori, denominatori, campione, periodo, quota unresolved/pending e segmentazioni pertinenti. Non mescolare orizzonti/timeframe/criteri incompatibili. Il fallimento deve restare visibile anche quando i successi sono zero o il campione è piccolo.

## 10. SCANNERTAB e scanner

SCANNERTAB contiene snapshot/read model versionati e rapidi, con timestamp di calcolo, validità, universo, copertura, fonti, schema, versione MRC, qualità e limiti. Priorità funzionale:
1. pattern /CANDELE con outcome maturi e validati;
2. tassi successo/fallimento per ogni comando/versione;
3. evidenze di prezzo, regime, indicatori ed eventi/catalizzatori verificati;
4. casi pending/unresolved chiaramente separati.

Gli scanner leggono SCANNERTAB e non ripetono acquisizioni/calcoli già presenti. Possono richiedere on-demand il contesto intraday odierno. Distinguere sempre PRE-BREAKOUT (formazione non ancora rotta) e BREAKOUT (rottura verificata con regole, timestamp, timeframe, volume/condizioni e invalidazione espliciti).

## 11. Contratto dati, manifest e accettazione

Ogni record include dove applicabile: `record_id`, `schema_version`, `issuer_id`, `instrument_id`, `listing_id`, `record_type`, `valid_time`, `known_at`, `ingested_at`, `source_name`, `source_url`, `source_record_id`, `source_sha256`, currency, `quality_status`, `algorithm_id/version`, `input_record_ids`, payload e limitations. Timestamp timezone-aware; conservare originale e normalizzare UTC. Valute native preservate; missing non è zero.

Il manifest dichiara universo/versione, componenti e listing coperti, membership e validità, fonti effettivamente interrogate, ultimo aggiornamento, copertura temporale, metriche per strumento/mercato/timeframe, duplicati/conflitti, lacune, errori/retry, checkpoint, file pubblicati, hash, conteggi, schema e stato di verifica remota.

Completamento consentito soltanto dopo:
1. preflight e test contrattuali;
2. catalogo ufficiale costruito, riconciliato e versionato;
3. acquisizioni reali e report di copertura/errori;
4. staging e validazione;
5. upload MEGA e read-back indipendente;
6. verifica SHA-256, dimensioni, conteggi e manifest;
7. SCANNERTAB consumabile con outcome e tassi;
8. lacune e fonti non disponibili esplicitamente riportate.

Test verdi, codice presente o manifest locale non equivalgono a produzione completata.

## 12. Sequenza esecutiva

P0 preflight read-only di Termux, dipendenze, accesso MEGA, schema e directory remote.
P1 costruzione catalogo ufficiale con identità/listing/membership, modalità dry-run.
P2 adapter prezzi e ricerca catalizzatori con checkpoint e stato per fonte.
P3 ledger append-only, publisher MEGA e verifica remota.
P4 MRC outcome, pattern /CANDELE, metriche per comando e walk-forward.
P5 SCANNERTAB e integrazione scanner in shadow mode.
P6 esecuzione controllata su Termux e certificazione solo dopo verifica MEGA.

La realizzazione deve usare l'ambiente Termux effettivamente rilevato, non presumere path o runner preesistenti. Se manca un prerequisito, fermarsi in sicurezza, stampare il motivo e non modificare MEGA. Il codice deve essere consegnato in un unico blocco completo, copiabile, con verifiche preventive, report diretto a schermo e nessuna richiesta di aprire manualmente file TXT.

## 13. Stato della produzione

La destinazione unica dei risultati è `mega:DATA/SIMULAZIONARIO_EVIDENZE_CERTIFICATE`. La produzione è considerata realizzata soltanto quando i dati, MRC_KNOWLEDGE, SCANNERTAB e il manifest sono presenti e verificati direttamente su MEGA. Codice eseguito, test superati o file locali non costituiscono prova di produzione.


## 14. Tracciabilità della direttiva PR #60 su main

La direttiva operativa associata a **PR #60** è registrata e mantenuta nel presente contratto canonico su `main`. Per il perimetro Market Fabric, la destinazione MEGA, le regole di identità/listing, l'immutabilità, MRC e SCANNERTAB, fa fede esclusivamente la versione corrente di questo documento su `main`.

La documentazione o gli artefatti di PR #60 conservati fuori da `main` hanno valore storico/di provenienza e non prevalgono su questa specifica. Non si deve dedurre da questa annotazione che PR #60 sia stata integrata come codice eseguibile, né che la pipeline o il popolamento MEGA siano già completati.

Ogni esecuzione per la definizione del perimetro deve registrare nel manifest:
- riferimento di provenienza: `PR #60`;
- contratto applicato: `docs/MARKET_FABRIC_V2_CONTRACT.md` su `main`;
- versione/hash del contratto usato;
- run_id, timestamp, esito di preflight e verifica remota MEGA.

La definizione del perimetro è un artefatto distinto dall'acquisizione dei componenti e dei dati di mercato. Le parti non ancora determinate da fonti ufficiali restano esplicitamente `PENDING_VERIFICATION`; non sono completate tramite stime, vecchie watchlist o deduzioni.

## 15. Regole operative GitHub, main, Termux e MEGA

Le seguenti regole sono vincolanti per il lavoro corrente:

- **GitHub:** utilizzarlo esclusivamente per leggere le informazioni provenienti dal terminale Termux e consultare lo stato attuale del progetto.
- **main:** è il riferimento del progetto attuale; non introdurre modifiche o pubblicazioni ulteriori rispetto alle annotazioni esplicitamente autorizzate dall'utente.
- **Nessun commit** operativo, salvo la singola scrittura documentale espressamente autorizzata dall'utente.
- **Nessun branch** da creare, cambiare o utilizzare come area di lavoro.
- **Nessuna PR nuova o pregressa** come riferimento operativo per lo svolgimento del lavoro.
- Nessun ripristino, pull, merge, checkout o altra modifica Git.
- Nessuna cancellazione o sovrascrittura non autorizzata.

Il lavoro operativo procede su **Termux e MEGA**. Per tutti gli universi e per ogni lotto si applica obbligatoriamente questa sequenza:

1. riuso degli artefatti e dei dati già presenti;
2. inventario e riconciliazione delle evidenze locali e remote;
3. verifica di integrità, copertura e stato di completamento;
4. acquisizione incrementale esclusivamente delle lacune documentate.

I test già superati non si ripetono, salvo una ragione tecnica concreta, documentata e pertinente. La sola differenza di conteggio tra acquisizioni non costituisce, da sé, una ragione sufficiente per ripetere una scansione completa.

La segnalazione Git `behind` non deve innescare aggiornamenti, riallineamenti o altre operazioni Git: è irrilevante ai fini dell'esecuzione su Termux e MEGA.

**Vincolo di sicurezza:** ogni procedura deve essere non distruttiva per impostazione predefinita. Nessun dato storico, file locale o artefatto MEGA può essere cancellato, riscritto o sovrascritto senza autorizzazione esplicita. Le nuove acquisizioni devono essere idempotenti, tracciate e limitate alle integrazioni necessarie.
