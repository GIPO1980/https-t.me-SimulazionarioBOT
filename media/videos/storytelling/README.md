# Archivio storytelling SIMULazionario

Questa cartella conserva la memoria narrativa persistente degli episodi: concept approvati, copioni, dialoghi, storyboard, shot list, note di regia e versioni. È distinta da `media/videos/episodes/` (render e deliverable) e da `media/videos/characters/` (bibbia visiva e reference canoniche).

## Flusso obbligatorio
1. Consultare `docs/graphic-output/README.md` e le regole permanenti.
2. Consultare `media/videos/VIDEO_ARCHITECTURE.md` e `media/videos/INTRO-VIDEO-DISCLAIMER.md`.
3. Aprire il copione/storyboard approvato in questa cartella.
4. Consultare la Character Bible e le schede canoniche in `assets/characters/`; usare solo reference grafiche effettivamente presenti e approvate.
5. Usare video precedenti soltanto come sorgenti di continuità/ritmo; estrarre e approvare i singoli frame prima di riutilizzarli come reference per nuove generazioni.
6. Salvare ogni modifica concordata nel documento, con versione, prima di procedere al render.

## Regola nomi
Nei dialoghi e nelle chiamate dirette: **GIPO** e **IVO**. «DONROPLI IVO» è il nome scenico completo di IVO. Edison/Tesla sono soltanto analogie di produzione non dialogate, mai nomi usati dai personaggi.

Ogni episodio deve avere una cartella identificata e contenere, ove disponibili: `concept.md`, `script.md`, `storyboard.md`, `references/` e un manifest che colleghi i deliverable.

## Regole di produzione rapida (27 novembre 2026)
- Stile preferito: caricaturale steampunk, colorato/accattivante, con personaggi espressivi e azioni leggibili.
- Dialoghi e narratore ridotti alle battute che fanno avanzare la storia; sottotitoli brevi e chiari.
- Audio essenziale ma curato: musica originale o con licenza adeguata e pochi effetti puntuali; mix comprensibile.
- Durata obiettivo **3–10 minuti**; ritmo agile, animazioni semplici ma effettive, nessun riempitivo.
- Non considerare un teaser statico con zoom/pan come episodio: servono scene animate/interazioni e una progressione narrativa.
- Workflow: storyboard breve -> scene -> montaggio -> anteprima narrativa -> controlli tecnici -> approvazione utente -> pubblicazione.

## Archivio personaggi canonici per `/video`
Prima di scrivere storyboard, dialoghi o generare scene, consultare la [Character Bible](../characters/CHARACTER_BIBLE.md) e le schede in [`assets/characters/`](../../../assets/characters/README.md). I personaggi devono restare caricaturali e coerenti con il master approvato. Le immagini master non sono considerate archiviate finché i relativi file non sono presenti nella cartella reference e approvati.


## Location e sfondi ricorrenti
Prima di progettare o generare gli ambienti, consultare la [Location Bible](../locations/LOCATION_BIBLE.md). Riutilizzare i master approvati e le sole varianti consentite; ogni location impiegata va indicata nel manifest dell'episodio con ID e versione. Le descrizioni e le proposte non equivalgono a sfondi generati o approvati.


## Oggetti di scena ricorrenti
Prima di progettare o generare oggetti, accessori, giornali, veicoli o dettagli di costume, consultare la [Item Bible](../items/ITEM_BIBLE.md). Riutilizzare gli asset approvati e registrare nel manifest di ogni episodio gli ID e le versioni degli oggetti utilizzati. Le schede testuali non equivalgono a immagini master già approvate.


## Storytelling ricorrente — Rassegna scanner all'apertura dei mercati (PROPOSTA APPROVATA COME FORMAT)

### Premessa narrativa
I personaggi-amici che hanno un quotidiano in mano (GIPO con **LeSòle24ore**, IVO con **PorcLeMonde**, FERNAN DALIO con **MdF**) si interrogano su cosa comprare e su quali opportunità stiano emergendo sui mercati. I giornali sono oggetti di scena ricorrenti: inquadrature brevi e leggibili, con titoli e grafici fittizi/curati in compositing, senza attribuire loro notizie reali inventate.

### Arrivo di Elena: inizio della rassegna
L'arrivo di **ELENA ARUTTOB** è il segnale narrativo che dà il via alla rassegna operativa. La scena passa dalla conversazione informale a una sequenza dinamica di scanner. Elena può introdurre il primo motore e poi lasciare la parola agli altri personaggi.

### Alternanza dei motori
- I personaggi si alternano alla conduzione e alla spiegazione dei motori di analisi effettivamente disponibili nel bot.
- Ogni personaggio presenta uno scanner, ne spiega in modo semplice cosa cerca e commenta il risultato visualizzato.
- Esempi di motori da assegnare ai personaggi: /gap e /fake; gli altri comandi vanno inseriti solo dopo aver verificato che esistano e siano operativi nella versione corrente del bot.
- Evitare che tutti i personaggi recitino la stessa funzione: assegnare turni, carattere e stile espositivo distinti, mantenendo le voci canoniche.
- La sequenza può alternare personaggio in scena, schermata/PNG del risultato, dettaglio del grafico e reazione degli amici.

### Grafici, PNG e voce
- I PNG generati per ciascun motore possono fungere da tavole visive per cambiare scena e mostrare il risultato; il passaggio deve essere montato con stacchi/transizioni coerenti. Un PNG statico non va descritto come animazione fluida: eventuali movimenti di camera o animazioni vanno realizzati e verificati separatamente.
- Le descrizioni dei grafici, dei livelli e dei segnali possono essere recitate dalla voce del personaggio che presenta il motore, con frasi brevi, numeri pronunciati chiaramente e sottotitoli sincronizzati.
- La voce deve descrivere solo ciò che è effettivamente visibile e restituito dallo scanner: niente ticker, prezzi, segnali, probabilità o livelli inventati. Se un dato manca o il motore non restituisce candidati, il personaggio lo dichiara chiaramente.
- Il manifest deve collegare ogni scena al comando realmente eseguito, al risultato/PNG sorgente, al personaggio narrante e alla versione degli asset impiegati.

### Slot temporali degli scanner iniziali
- **10:01 ora di Roma:** slot riservato all'esecuzione/presentazione di `/gap` e `/fake` nella sessione europea.
- **15:01 ora di Roma:** slot riservato all'esecuzione/presentazione di `/gap` e `/fake` nella sessione USA.
Questi slot non chiudono la rassegna e non interrompono gli approfondimenti di Elena. I comandi devono essere realmente eseguiti e i relativi output/timestamp conservati.

### Ritmo base di un episodio
1. Conversazione iniziale tra gli amici con i giornali: «Cosa compriamo oggi?»
2. Arrivo di Elena: stacco musicale/visivo e apertura della rassegna.
3. Primo personaggio lancia il proprio scanner (es. /gap), compare il PNG e il personaggio ne legge i punti chiave.
4. Secondo personaggio presenta un altro motore (es. /fake), con nuovo PNG e commento vocale.
5. Gli altri personaggi si alternano con i motori disponibili, senza ripetizioni inutili.
6. Brevi reazioni e passaggio agli approfondimenti di Elena; lo slot 10:01/15:01 resta dedicato ai risultati effettivi di /gap e /fake, senza chiudere la rassegna.

Questo è un format narrativo ricorrente, non una promessa che tutti i motori siano già integrati in /video: prima della produzione va verificato l'elenco dei comandi realmente disponibili e la possibilità di acquisirne output e PNG.


### Automazione per fascia oraria — selezione della sessione (Europe/Rome)
La routine narrativa distingue sessione europea e sessione USA, mantenendo separati mercati, ticker, notizie e output:
- **Sessione europea:** lo slot delle **10:01** è riservato all'esecuzione/presentazione di `/gap` e `/fake`. Elena approfondisce successivamente i ticker ottenuti con `/news` e `/contesto`, fino al passaggio a Colombo delle **10:50**.
- **Sessione USA:** la routine mantiene l'avvio indicativo dalle **13:00**; lo slot delle **15:01** è riservato all'esecuzione/presentazione di `/gap` e `/fake`. Elena approfondisce successivamente i ticker ottenuti fino al passaggio a Colombo delle **15:30**.
- **Gli slot 10:01 e 15:01 non sono orari di chiusura**: non interrompono la rassegna né la fase informativa di Elena.
- **Passaggio di conduzione:** Europa **10:50** e USA **15:30**, sempre ora di Roma (`Europe/Rome`). Da quel momento conduce George Colombo.
- **Fine della rassegna:** la rassegna prosegue con Colombo e, successivamente, con ErMao e Stefan secondo la disponibilità degli output e termina soltanto alla **chiusura del rispettivo mercato**.
- **Separazione obbligatoria:** durante la sessione USA non inserire titoli o segnali europei nella selezione operativa; durante la sessione europea non presentare la selezione USA come se fosse quella della sessione in corso. Eventuali confronti macro/indici globali sono ammessi solo se chiaramente etichettati come contesto, non come candidati della sessione.
- **Attivazione automatica:** /video deve leggere l'ora con fuso Europe/Rome e scegliere la sessione corrispondente. Non fingere esecuzioni automatiche se scheduler e orchestrazione non sono implementati.
- **Tracciabilità:** registrare nel manifest sessione, fuso, slot pianificati, orari effettivi, mercato consentito e timestamp originali di ogni dato. Se una fonte o uno scanner non è disponibile, dichiararlo senza sostituire dati mancanti con stime inventate.

Questa è una regola di progettazione e automazione da implementare e collaudare: il suo inserimento nella documentazione non significa che gli scheduler o l'attivazione automatica siano già operativi.


### Ruolo di ELENA ARUTTOB — approfondimento informativo collegato agli scanner
Elena ha un ruolo specifico: non conduce una rassegna generalista di notizie. Interviene dopo l'estrazione dei ticker da parte degli scanner e approfondisce soltanto i titoli effettivamente selezionati:
- **Output di /gap → /news:** per ciascun ticker restituito da /gap, associare ed eseguire /news sullo stesso ticker. Elena seleziona le notizie realmente pertinenti, ne propone un breve riassunto in italiano e spiega i possibili catalizzatori e le ripercussioni sul titolo, distinguendo fatti, interpretazioni e incertezze.
- **Output di /fake → /contesto:** per ciascun ticker restituito da /fake, associare ed eseguire /contesto sullo stesso ticker. Elena presenta soltanto gli elementi di contesto pertinenti per interpretare il movimento e il possibile falso breakout, senza trasformare l'intervento in una panoramica scollegata dal segnale.
- **Vincolo di corrispondenza:** ticker e sessione devono corrispondere esattamente tra scanner e approfondimento. Non aggiungere titoli che non siano stati estratti da /gap o /fake nella sessione in corso.
- **Nessun riempitivo:** se /news o /contesto non restituisce elementi attendibili/pertinenti, Elena dichiara che non risultano informazioni utili disponibili. Non inventare notizie, cause, catalizzatori o relazioni causali.
- **Tracciabilità:** nel manifest registrare ticker sorgente, scanner d'origine, comando informativo associato, timestamp e fonti dell'output, lingua originale e stato della traduzione/sintesi italiana.

Gli abbinamenti /gap→/news e /fake→/contesto sono regole editoriali del format; prima dell'automazione va verificato che entrambi i comandi siano presenti, funzionanti e richiamabili dal flusso /video.



## Regola aggiornata di conduzione — Elena nella fase iniziale, Colombo sui pattern
Questa sezione aggiorna e prevale sulle precedenti formulazioni della rassegna che lasciavano indefinita l'alternanza dei ruoli o assegnavano a Elena una presenza informativa continuativa.

### Prima fase: Elena
- Elena interviene soltanto nella fase iniziale di negoziazione, durante la lettura degli output di /gap e /fake.
- Associa /gap → /news e /fake → /contesto, sempre sugli stessi ticker, mercato e sessione dello scanner sorgente.
- I suoi approfondimenti terminano al passaggio orario a Colombo: **10:50** per l'Europa e **15:30** per gli USA (Europe/Rome).

### Seconda fase: George Colombo
- Dopo le **10:50** nella sessione europea e dopo le **15:30** nella sessione USA, Colombo diventa il conduttore principale della ricerca dei pattern.
- Il suo tratto distintivo è l'ossessione per le medie mobili: incroci, pendenze, allineamenti, distanza prezzo/media e conferme su più timeframe.
- La narrazione deve distinguere pattern confermati, configurazioni in formazione e assenza di conferme. Colombo non deve inventare risultati né trasformare /candele, /kumo o /bands in segnali che gli output non contengono.
- La scelta dei comandi e la loro effettiva disponibilità vanno verificate nella versione corrente del bot; il ruolo narrativo non prova che i comandi siano già integrati in /video.

### Outfit legati al comando
- /Cloud: impermeabile beige da detective.
- /bands: sporco di grasso e sudato, in assetto da meccanico.
- /candele: felice e soddisfatto.
- /kumo e ricerca pattern: look investigativo standard con impermeabile beige, finché non viene approvata un'altra variante.

Le soglie **10:50 EU** e **15:30 USA** sono orari di passaggio della conduzione da Elena a Colombo. Gli orari **10:01 EU** e **15:01 USA** restano invece riservati ai comandi **/gap** e **/fake**: non sono stati eliminati e non rappresentano la chiusura della rassegna. Dopo Colombo si alternano ErMao e Stefan in base agli output realmente disponibili. La rassegna termina alla **chiusura del rispettivo mercato**. Tutti gli orari sono Europe/Rome e devono rispettare ora solare/legale.



## Sorteggio dei presentatori per /gap e /fake
Nella prima fase della rassegna, il personaggio che presenta ciascun risultato di /gap o /fake viene scelto casualmente tra **GIPO, IVO e FERNAN DALIO**. Associare sempre il quotidiano corretto: GIPO con LeSòle24ore, IVO con PorcLeMonde, Fernan Dalio con MdF. Evitare, quando possibile, che lo stesso personaggio conduca due segmenti consecutivi. Il sorteggio cambia solo il narratore: ticker, dati, livelli, segnali e timestamp devono provenire dall'output reale. Elena resta responsabile degli approfondimenti /news e /contesto sui ticker selezionati; dopo le soglie 10:50 EU e 15:30 USA la conduzione della ricerca pattern passa a Colombo.

## 17. Nuove rubriche e assegnazione dei conduttori — 28 novembre 2026

La rassegna assegna i segmenti come segue:

| Comando | Funzione | Conduttore |
|---|---|---|
| `/frattale` | Analisi frattale | **ErMao Vontry** |
| `/SHORT` | Opportunità ribassiste | **ErMao Vontry** |
| `/trend` | Rotture delle trendline | **Stefan Inho** |
| `/LONG` | Opportunità rialziste | **Stefan Inho** |

### Direzione narrativa
- ErMao presenta `/frattale` e `/SHORT` con accento portoghese marcato ma comprensibile e una presenza carismatica/assertiva da leader in conferenza stampa: frasi incisive, pause strategiche, ironia asciutta e provocazione giocosa. Il riferimento generale alle interviste di José Mourinho non autorizza imitazione vocale o copia della sua cadenza personale. Traduce il risultato tecnico in poche frasi semplici, senza aggiungere livelli o segnali non restituiti.
- Stefan presenta `/trend` e `/LONG` con chiarezza e precisione. Per `/trend` la distinzione tra rottura confermata, tentativo/in formazione e assenza di conferma è obbligatoria. Per `/LONG` non aggiunge ticker, prezzi o motivazioni assenti dall'output.
- I due personaggi mantengono le caratteristiche visive canoniche. Stefan è il più basso del cast, ha capelli brizzolati e barba corta; outfit e voce restano da definire.
- Ogni segmento deve mostrare o citare solo output effettivamente ottenuti, con ticker, mercato/sessione e timestamp. Se il comando fallisce o non produce candidati, dichiararlo; niente segnali simulati.

Queste sono assegnazioni editoriali e non attestano che i quattro comandi siano già collegati automaticamente a `/video`.


## Gag ricorrente — «Stella» contro GIPO (Stellantis)

Nei dialoghi tra FERNAN DALIO e GIPO, quando Stellantis registra un rialzo forte e verificato:
- Fernan può esultare chiamandola affettuosamente «Stella».
- GIPO, detrattore di Stellantis, prova a sminuire il rialzo con una spiegazione assurda: «Maselati ai cinesi altrimenti non si spiega sto rialzo» oppure «avranno venduto ALFA LOMEO ai cinesi».
- Le grafie «Maselati» e «ALFA LOMEO» sono storpiature volute e vanno mantenute esattamente così.
- Alternare le due battute e lasciare spazio alla reazione di Fernan; non trasformare ogni rialzo in una gag ripetitiva.
- La gag si attiva soltanto su un forte rialzo reale di Stellantis. La presunta vendita ai cinesi è una battuta inventata, mai una notizia, una voce o un fatto da presentare come vero.
- Il botta e risposta è colore narrativo: prezzi, variazioni, segnali e giudizi tecnici restano quelli degli output reali.


## Preferenze di FERNAN DALIO — Buzzi, Webuild e ricostruzione ucraina

Fernan è un grande amante di **Buzzi** e **Webuild**: li considera due titoli del cuore e tende a guardarli con entusiasmo. La ricostruzione dell'Ucraina è un tema ricorrente per le sue gag: grandi cantieri, cemento a palate, strade, ponti e infrastrutture da ricostruire.

Esempi di colore narrativo:
- «Quando partirà la ricostruzione, qui servirà cemento a palate!»
- «Ponti, strade, infrastrutture… Fernan sente già odore di grandi cantieri!»

Queste battute esprimono la fantasia e il tifo del personaggio, non costituiscono notizie o previsioni. Non affermare che la ricostruzione sia certa o imminente, né attribuire a Buzzi o Webuild commesse, contratti o finanziamenti senza fonti verificate. Il sentiment positivo di Fernan non deve alterare dati, selezione dei ticker, score o segnali: ogni commento sulla performance deve rispettare l'andamento effettivo.


## Assegnazione ufficiale dei sette mercati — 28 novembre 2026

| Mercato | Personaggio referente |
|---|---|
| FTSE MIB – Italia | **GIPO** |
| FTSE Italia Mid Cap – Italia | **ERMAO VONTRY** |
| Dow Jones – Stati Uniti | **IVO** |
| S&P 500 – Stati Uniti | **FERNAN DALIO** |
| Nasdaq Composite – Stati Uniti | **STEFAN INHO** |
| DAX 40 – Germania | **ELENA ARUTTOB** |
| EURO STOXX 50 – Eurozona | **GEORGE COLOMBO** |

Questa è la mappa editoriale canonica uno-a-uno. Il personaggio assegnato presenta il proprio mercato nei segmenti pertinenti; il manifest deve registrare mercato, personaggio, sessione, fonte e timestamp. L'assegnazione non autorizza a inventare dati e non dimostra da sola che la ripartizione sia già configurata nel database storico o nell'alimentazione BNP: l'integrazione tecnica va verificata separatamente.
