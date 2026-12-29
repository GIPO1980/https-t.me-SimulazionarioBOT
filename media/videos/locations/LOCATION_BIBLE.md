# Location Bible — SIMULazionario

**Versione:** 1.0
**Data:** 28 novembre 2026
**Stato:** struttura canonica iniziale; le location descritte come proposte restano da generare e approvare.

## 1. Scopo e autorità

Questa Bible è la fonte canonica per tutti gli ambienti, gli sfondi e i set ricorrenti dei video SIMULazionario. Serve a mantenere continuità visiva tra episodi, ridurre rigenerazioni inutili e permettere il riuso controllato di sfondi approvati.

La Location Bible è complementare a:
- [Video Architecture](../VIDEO_ARCHITECTURE.md)
- [Character Bible](../characters/CHARACTER_BIBLE.md)
- [Voice Bible](../../../assets/characters/VOICE_BIBLE.md)
- [Storytelling archive](../storytelling/README.md)
- [Intro / Disclaimer](../INTRO-VIDEO-DISCLAIMER.md)

GitHub è l'archivio canonico. Un prompt, una descrizione o una cartella vuota non equivalgono a uno sfondo generato, verificato o approvato.

## 2. Regole visive globali

- **Universo:** cartoon caricaturale, comico, espressivo e curato, con identità steampunk SIMULazionario. Evitare fotorealismo salvo richiesta esplicita per una singola gag.
- **Continuità:** geometria, disposizione degli elementi, materiali, palette e oggetti distintivi devono rimanere riconoscibili tra le scene.
- **Composizione:** prevedere spazio libero per personaggi, titoli, sottotitoli e azione; non collocare dettagli importanti dietro i soggetti.
- **Profondità:** distinguere primo piano, piano d'azione e sfondo; usare prospettiva coerente e punti di fuga stabili.
- **Illuminazione:** definire direzione, temperatura e intensità principali; le variazioni di orario sono varianti controllate.
- **Animabilità:** progettare fondali che consentano movimenti di camera e personaggi senza deformare gli elementi architettonici.
- **Formato master:** 16:9 orizzontale, preferibilmente 1920×1080; generare/archiviare anche versioni 1280×720 quando serve alleggerire la pipeline. Conservare il master alla massima qualità disponibile.
- **Nessun testo casuale:** insegne, loghi, grafici e scritte devono essere specificati; evitare pseudo-testo generato. Inserire testo e marchi in post-produzione quando possibile.
- **Nessuna modifica arbitraria:** non cambiare layout, oggetti fissi o identità della location senza registrare una variante approvata.

## 3. Stati degli asset

Ogni location e ogni immagine devono avere uno stato esplicito:
- **PROPOSTA:** idea o prompt, non ancora generata.
- **GENERATA — DA VERIFICARE:** immagine prodotta ma non controllata.
- **IN REVISIONE:** difetti o modifiche richieste.
- **APPROVATA — MASTER:** riferimento canonico riutilizzabile.
- **ARCHIVIATA:** non più corrente, conservata per tracciabilità.

Non definire mai una location APPROVATA — MASTER senza conferma dell'utente. Non sovrascrivere un master approvato: creare una nuova versione e registrare la modifica.

## 4. Scheda standard per ogni location

Copiare questo modello per ogni nuovo ambiente:

### [ID] — [NOME LOCATION]
- **Stato:** PROPOSTA / GENERATA — DA VERIFICARE / IN REVISIONE / APPROVATA — MASTER / ARCHIVIATA
- **Funzione narrativa:**
- **Descrizione generale:**
- **Stile architettonico e forme:**
- **Palette colori e materiali:**
- **Illuminazione / ora del giorno:**
- **Elementi fissi (non spostare):**
- **Elementi mobili / animabili:**
- **Punto di vista e inquadrature master:**
- **Spazio per personaggi e sottotitoli:**
- **Suoni ambientali suggeriti:**
- **Varianti consentite:**
- **Varianti vietate:**
- **Personaggi associati:**
- **Prompt master (solo dopo approvazione):**
- **File master / reference:**
- **Versione e data approvazione:**
- **Note QA:**

## 5. Registro iniziale delle location

Le seguenti voci sono categorie iniziali da sviluppare, non immagini già esistenti o approvate. Gli ID sono stabili e vanno mantenuti.

### LOC-001 — Studio / Redazione SIMULazionario
- **Stato:** PROPOSTA
- **Funzione narrativa:** luogo principale per introduzioni, commenti di mercato, confronti e dialoghi ricorrenti.
- **Direzione visiva:** redazione finanziaria cartoon-steampunk; grande schermo per grafici, mappe e ticker; scrivanie e dettagli meccanici coerenti.
- **Elementi da definire nel master:** posizione dello schermo principale, tavolo, sedute, finestre, orologio/ingranaggi, logo e disposizione delle luci.
- **Nota:** il logo ufficiale va inserito come asset originale, non rigenerato in forma approssimativa.

### LOC-002 — Sala operativa / Trading room
- **Stato:** PROPOSTA
- **Funzione narrativa:** analisi, allarmi, decisioni LONG/SHORT e gag sui mercati.
- **Direzione visiva:** parete di monitor, pannelli dati e postazioni; grafici leggibili solo se inseriti in post-produzione.
- **Nota:** distinguere questa sala dallo Studio/Redazione; non creare una copia con soli monitor aggiunti.

### LOC-003 — Officina-laboratorio di GiPo
- **Stato:** PROPOSTA
- **Funzione narrativa:** invenzioni, esperimenti, macchine assurde e transizioni narrative.
- **Direzione visiva:** laboratorio steampunk eccentrico, rame, ottone, tubi, valvole, bobine e dispositivi inventivi; atmosfera energica ma ordinata nella composizione.
- **Continuità:** preservare gli oggetti fissi una volta approvato il master.

### LOC-004 — Esterno / Piazza del mondo SIMULazionario
- **Stato:** PROPOSTA
- **Funzione narrativa:** establishing shot, arrivi/partenze e scene corali.
- **Direzione visiva:** piazza urbana cartoon con dettagli steampunk discreti, architetture riconoscibili e spazio per entrate dei personaggi.
- **Nota:** definire una geografia stabile prima di generare angolazioni alternative.

### LOC-005 — Set intro / Disclaimer
- **Stato:** DA VERIFICARE
- **Funzione narrativa:** intro standard di ogni video.
- **Asset vincolanti:** logo SIMULazionario, cornice steampunk approvata, testo integrale del disclaimer e impostazione crawl già descritta in INTRO-VIDEO-DISCLAIMER.md.
- **Nota:** la cornice grafica è stata indicata come asset strategico dall'utente, ma il file immagine non risulta ancora verificato nell'archivio. Non ricostruirla né dichiararla presente finché non viene recuperata e approvata.

### LOC-006 — Set esterno / ambientazione speciale
- **Stato:** PROPOSTA
- **Funzione narrativa:** episodi ambientati in luoghi specifici richiesti dalla storia.
- **Regola:** creare una scheda dedicata per ogni location ricorrente; le ambientazioni occasionali possono essere registrate nel manifest dell'episodio e promosse qui se riutilizzate.

## 6. Varianti e riuso

- Una location approvata può avere varianti controllate: giorno/notte, luce d'emergenza, schermi attivi/spenti, inquadratura larga/media/dettaglio.
- Le varianti non devono alterare la pianta, gli elementi fissi o la palette identificativa.
- Conservare un master pulito senza personaggi e senza testo temporaneo; generare separatamente eventuali plate con personaggi.
- Per movimenti di camera, preferire una singola scena master con profondità e livelli separabili quando la pipeline lo consente.
- Registrare nel manifest di ogni episodio gli ID e le versioni delle location utilizzate.

## 7. Organizzazione file consigliata

- `media/videos/locations/LOCATION_BIBLE.md` — questo documento.
- `media/videos/locations/<LOCATION_ID>_<slug>/` — reference e note per la singola location.
- `media/videos/locations/<LOCATION_ID>_<slug>/references/` — immagini generate e reference.
- `media/videos/locations/<LOCATION_ID>_<slug>/master/` — soltanto asset approvati.
- `media/videos/storytelling/<slug-episodio>/manifest.md` — ID/versioni delle location impiegate.

Non archiviare file duplicati inutili. Conservare le bozze solo se utili a ricostruire decisioni o revisioni.

## 8. QA obbligatorio

Prima di approvare una location controllare:
1. coerenza con lo stile cartoon-steampunk SIMULazionario;
2. leggibilità della composizione e spazio per i personaggi;
3. continuità di geometria, oggetti fissi, palette e prospettiva;
4. assenza di testo casuale, loghi deformati o dettagli incoerenti;
5. possibilità di riuso in più episodi e inquadrature;
6. qualità sufficiente per il formato video previsto;
7. corrispondenza tra file archiviato, ID, versione e stato dichiarato.

## 9. Regola per il comando /video

Prima di generare uno sfondo, `/video` deve:
1. consultare questa Location Bible;
2. cercare una location APPROVATA — MASTER compatibile;
3. riutilizzare il master o una sua variante consentita se esiste;
4. generare una nuova location solo se non esiste un master adatto;
5. sottoporre la nuova immagine a verifica e approvazione prima di promuoverla a master;
6. registrare location ID e versione nel manifest dell'episodio.

La generazione automatica non può trasformare da sola una proposta in un asset canonico approvato.



## Nota di regia — passaggio Elena / Colombo (28 novembre 2026)
Nei set ricorrenti prevedere una transizione leggibile tra la prima fase informativa di Elena (approfondimenti /news e /contesto collegati a /gap e /fake) e la rubrica pattern condotta da George Colombo. Il passaggio avviene dopo le **10:50** per la sessione europea e dopo le **15:30** per la sessione USA, secondo il fuso Europe/Rome. Il set deve lasciare spazio a un cambio di personaggio, inquadratura e tono; non è richiesta una nuova location né un nuovo master di sfondo. Le varianti outfit di Colombo sono definite nell'Item Bible e non vanno confuse con varianti della location.

## Aggiornamento — conduzione dei segmenti scanner (28 novembre 2026)

La location scelta per ogni segmento deve supportare la leggibilità del grafico e la continuità del personaggio, senza introdurre nuove location canoniche non approvate. Assegnazioni narrative: ErMao Vontry conduce `/frattale` e `/SHORT`; Stefan Inho conduce `/trend` e `/LONG`. Per Stefan rispettare la statura più bassa del cast, i capelli brizzolati e la barba corta; per ErMao mantenere fisico atletico, infradito e costume slip. Le location e gli sfondi non devono alterare queste proporzioni o caratteristiche. L'assegnazione non implica che siano già disponibili ambienti master specifici per tali rubriche.
