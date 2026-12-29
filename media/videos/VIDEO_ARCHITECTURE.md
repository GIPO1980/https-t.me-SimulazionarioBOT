# Architettura del comando `/video` — SIMULazionario

**Versione:** 1.2
**Data:** 28 novembre 2026
**Stato:** specifica architetturale concordata; integrazione automatica nel bot e collaudo end-to-end da verificare separatamente.

## 1. Obiettivo
Trasformare `/video` in un flusso di produzione audiovisiva modulare per video caricaturali, divertenti e riconoscibili SIMULazionario, utilizzabile prevalentemente da smartphone Android. Priorità: audio coinvolgente e ben coordinato, dialoghi essenziali, animazioni fluide, file finale leggero. Evitare abbonamenti obbligatori; servizi esterni sono adottabili solo dopo aver verificato disponibilità reale di piani/crediti gratuiti, limiti, watermark e diritti d'uso.

## 2. Fonti canoniche e archivio permanente
GitHub è la fonte ufficiale e persistente del progetto:
- Logo: `assets/SIMULazionario_logo.svg`.
- Schede personaggi: `assets/characters/<PERSONAGGIO>/README.md`.
- Character Bible: `media/videos/characters/CHARACTER_BIBLE.md`.
- **Voice Bible:** `assets/characters/VOICE_BIBLE.md`.
- **Location Bible:** `media/videos/locations/LOCATION_BIBLE.md`.
- **Item Bible:** `media/videos/items/ITEM_BIBLE.md`.
- Profili vocali individuali: `assets/characters/<PERSONAGGIO>/VOICE.md`.
- Storytelling, copioni e storyboard: `media/videos/storytelling/`.
- Regole di intro: `media/videos/INTRO-VIDEO-DISCLAIMER.md`.
- Questa architettura: `media/videos/VIDEO_ARCHITECTURE.md`.

GitHub è la fonte ufficiale per le specifiche approvate. Prima di scrivere storyboard o generare scene, `/video` deve consultare Character Bible, Voice Bible, Location Bible, Item Bible e schede individuali. Per gli oggetti di scena deve cercare prima i master approvati e riutilizzarli; ogni oggetto impiegato va registrato nel manifest dell'episodio con ID e versione. Per ogni sfondo deve cercare prima un master di location approvato e riutilizzarlo; non rigenerare ambienti già canonici senza motivo. Le immagini e i campioni audio generati/ricevuti sono bozze finché non vengono approvati. Non sovrascrivere i master. Una cartella o una scheda testuale non equivale a un'immagine master o a un campione audio effettivamente archiviato.

### Personaggi canonici
Il cast canonico comprende **sette personaggi**: Fernan Dalio, Elena Aruttob, ErMao Vontry, George Colombo, GiPo, Donropli Ivo e Stefan Inho. Le caratteristiche visive e narrative sono definite nella Character Bible e nelle rispettive schede individuali. ErMao parla in italiano con accento portoghese marcato ma comprensibile. La sua direzione vocale originale unisce presenza carismatica da conferenza stampa, autorevolezza, frasi incisive, pause strategiche e ironia asciutta; il riferimento generale alle interviste pubbliche di José Mourinho non autorizza a imitarne la voce riconoscibile, la cadenza individuale o le frasi celebri.

## 3. Protocollo INTRO-VIDEO-DISCLAIMER — disclaimer ufficiale prodotto da /video
Il testo ufficiale del disclaimer è **il testo divertente integrale restituito dal comando Telegram `/video`**. Questo è e resta l'unico disclaimer da usare in ogni episodio: non esiste un secondo disclaimer breve/sintetico da anteporre, sostituire o usare come alternativa.

Il testo di `/video` va riprodotto e narrato integralmente, senza riassunti, tagli, parafrasi o correzioni, preservando battute, emoji, paragrafi e nota legale. La traccia vocale deve essere ricavata da quel testo esatto; sottotitoli e testo a schermo devono corrispondere alla versione integrale. Se il messaggio viene aggiornato, audio e sottotitoli si aggiornano sulla nuova versione canonica.

**Contratto di risposta del comando Telegram:** a ogni invocazione `/video`, il bot deve inviare un unico messaggio contenente esclusivamente il testo canonico riportato in `INTRO-VIDEO-DISCLAIMER.md`. Conservare identici caratteri, punteggiatura, emoji, spaziatura e ritorni a capo. Non anteporre né aggiungere saluti, intestazioni, spiegazioni, commenti, firme o altri messaggi. La parola conclusiva è `testa`, scritta senza interruzioni. Questo requisito riguarda la risposta Telegram; la produzione audiovisiva è un flusso separato e non deve alterare il testo.

Ogni episodio applica al medesimo testo la confezione audiovisiva standard descritta in `INTRO-VIDEO-DISCLAIMER.md`: logo SIMULazionario in dissolvenza, cornice grafica Steampunk approvata, impaginazione/scorrimento leggibile, voce italiana espressiva con tempi comici, musica ed effetti sincronizzati. La durata è variabile e deve essere quella necessaria a pronunciare e leggere tutto il testo con chiarezza: l'integrità del disclaimer prevale su qualsiasi durata prefissata.

- Stato verificato: logo SVG presente; la cornice grafica va riutilizzata quando il file master sarà disponibile/verificato. Il testo canonico è l'output integrale di `/video`; non creare un testo alternativo più breve.

## 4. Storytelling e regia
Ricevere tema, applicare intro, preparare concept e scene, consultare personaggi e profili vocali, preparare storyboard/shot list/dialoghi/sottotitoli, progettare audio in parallelo, produrre e montare, verificare e sottoporre il risultato all'approvazione utente. Libertà creativa nella regia e nelle gag, ma nessuna libertà di alterare identità, caratteristiche canoniche, nomi o voci già definite.

## 5. Audio-first e Voice Bible
La Voice Bible è il riferimento vincolante per la continuità sonora:
- Consultarla prima di assegnare voci o scrivere battute.
- Rispettare accenti e profili vocali canonici; ErMao: italiano con accento portoghese marcato ma comprensibile, voce originale carismatica e assertiva con pause strategiche, ironia asciutta e frasi incisive.
- Non inventare timbro, altezza, ritmo o intercalari non ancora definiti: indicare **DA DEFINIRE**.
- Usare campioni audio originali come riferimento solo nei limiti del consenso esplicito e dell'ambito autorizzato.
- La clonazione/replica vocale richiede consenso esplicito della persona riconoscibile per quello specifico uso; il semplice caricamento di un file non autorizza la clonazione.
- Non pubblicare campioni privati nel repository pubblico senza autorizzazione specifica; preferire conservare in GitHub solo metadati non sensibili.
- Musica originale o con licenza adeguata; effetti puntuali; dialoghi intelligibili.
- Verificare ascoltando il render finale, non soltanto controllando che la traccia sia stata generata.

## 6. Pipeline tecnica modulare
- Regia/orchestrazione `/video`: ricezione richiesta, applicazione regole, coordinamento.
- Templates/asset: logo, cornice, personaggi, reference, sfondi.
- Storyboard: concept, script, scene, inquadrature, timing, sottotitoli.
- Animazione: clip e movimenti fluidi.
- Audio: voci, musica, effetti e sincronizzazione.
- Montaggio/render: composizione, intro, audio, sottotitoli e codifica.
- Archivio: versionamento di script, reference approvate, profili vocali, manifest e deliverable.

Google Colab/Python e servizi di generazione video/audio sono opzioni da valutare, non dipendenze obbligatorie né garanzie di gratuità. Verificare termini e limiti correnti prima di ogni scelta.

**Regola runtime Colab (28 novembre 2026):** il notebook non deve fissare `gpuType=T4` né tentare di selezionare un modello GPU specifico. Rileva qualsiasi GPU NVIDIA effettivamente assegnata da Colab e la usa se disponibile. Se il runtime è CPU-only, esegue soltanto le fasi CPU-safe (preparazione grafica/close-up e disclaimer) e salta il rendering AI senza scaricare checkpoint o encoder pesanti. Google mantiene il controllo sull'assegnazione GPU. Il mount Google Drive viene riutilizzato se valido e verificato con una prova di lettura/scrittura; se il runtime è nuovo o il consenso è scaduto, Colab richiede l'autorizzazione OAuth dell'utente. Nessun automatismo deve aggirare tale consenso o fingere di riattivare una sessione terminata.

## 7. Formato e peso
Obiettivo: video snello e riproducibile su Android. **Risoluzione predefinita: 360p**. Output MP4/H.264 con audio AAC; mantenere leggibilità di testi, sottotitoli e grafici alla risoluzione scelta. Risoluzioni superiori sono profili alternativi soltanto quando richiesti o quando una sorgente/necessità tecnica lo impone. Durata obiettivo **3–10 minuti**; scene brevi modulari, animazioni semplici ma reali e riuso di asset approvati.

## 8. Controlli qualità obbligatori
- Logo e intro corretti; cornice e disclaimer nella versione approvata.
- Coerenza di personaggi, proporzioni, abiti, nomi, accenti e profili vocali.
- Animazioni fluide; dialoghi sincronizzati e intelligibili.
- Sottotitoli leggibili; musica/effetti non coprono le voci.
- Riproduzione effettiva del file MP4 su Android.
- Controllo durata, risoluzione, codec e dimensione.
- Nessun asset dichiarato presente se non verificato.
- Nessun episodio dichiarato completato prima dei controlli e dell'approvazione prevista.

## 9. Archivio per episodio
Ogni episodio ha una cartella in `media/videos/storytelling/<slug-episodio>/` con concept, script, storyboard, references, note audio e manifest, ove disponibili. Conservare versioni approvate; non cancellare asset canonici senza autorizzazione esplicita.

## 10. Stato e limiti — verifica repository 28 novembre 2026
Questa documentazione non certifica che `/video` sia già implementato o che provider esterni siano connessi/gratuiti.

**Già archiviato e verificato su GitHub:**
- Logo ufficiale SVG in `assets/SIMULazionario_logo.svg`.
- Schede testuali dei sette personaggi, Character Bible e Voice Bible.
- Location Bible e Item Bible.
- Protocollo `INTRO-VIDEO-DISCLAIMER`.
- Storytelling di base e copione `media/videos/storytelling/sfida-steampunk/script_v01.md`.
- Direzione vocale di ErMao aggiornata: accento portoghese, presenza carismatica e assertiva, ironia asciutta e pause strategiche; riferimento creativo generale a José Mourinho senza imitazione della voce reale.

**Ancora da acquisire, generare o validare:**
- La cornice Steampunk in file immagine non risultava presente nella verifica del repository. Il disclaimer ufficiale è il testo divertente integrale restituito da `/video`: non sostituirlo con una formula breve separata; conservarne esattamente il testo e usarlo per voce e sottotitoli.
- Le cartelle dei sette personaggi contengono schede testuali; non risultano archiviate reference grafiche master dei personaggi.
- Le location e gli oggetti sono descritti nelle rispettive Bible, ma non risultano ancora immagini master approvate.
- Campioni audio originali e voci sintetiche finali approvate non risultano archiviati.
- Il copione presente è un punto di partenza narrativo, non un episodio video completato.
- Il notebook Colab è stato aggiornato per rilevare qualsiasi GPU NVIDIA senza fissare una T4, riutilizzare il mount Drive verificato e riusare il disclaimer 360p già compresso. In assenza di GPU esegue soltanto le fasi CPU-safe. Questo aggiornamento non certifica ancora un render AI reale su Colab.

**Da implementare e collaudare:**
- Il comando `/video` e il suo orchestratore.
- Collegamento reale agli scanner e acquisizione automatica di output, grafici/PNG e timestamp.
- Scheduler e selezione delle sessioni EU/USA, inclusi i cambi orari.
- Generazione/animazione delle scene, sintesi vocale, musica/effetti, sottotitoli, montaggio e render MP4.
- QA end-to-end: coerenza dei personaggi, sincronizzazione, fluidità, leggibilità, dimensioni e riproduzione su Android.

Non dichiarare asset, voci, automazioni o video pronti finché non siano presenti e verificati. La clonazione vocale non è autorizzata automaticamente dalla creazione della Voice Bible.


## 11. Format narrativo ricorrente: rassegna scanner e passaggio ai pattern
Il format ricorrente parte da una scena conviviale: gli amici che hanno in mano i rispettivi quotidiani (GIPO/LeSòle24ore, IVO/PorcLeMonde, Fernan Dalio/MdF) si chiedono cosa comprare sui mercati. L'arrivo di Elena Aruttob costituisce il cue visivo e narrativo che apre la rassegna degli scanner.

La rassegna è condotta a turno dai personaggi: ciascuno presenta un motore di analisi realmente disponibile, spiega in linguaggio semplice cosa cerca e commenta il relativo output. /gap e /fake sono esempi iniziali di scanner da assegnare ai personaggi; altri motori si aggiungono soltanto dopo verifica della loro effettiva presenza e operatività nella versione corrente del bot.

Per ogni scanner:
- eseguire il comando reale e acquisire output e PNG effettivamente prodotti;
- usare il PNG come tavola/cambio scena, con montaggio e transizioni coerenti;
- affidare la lettura del grafico alla voce del personaggio in turno, con battute brevi, sottotitoli sincronizzati e numeri pronunciati chiaramente;
- attenersi rigorosamente ai dati restituiti: vietato inventare titoli, ticker, prezzi, livelli, segnali, score o timestamp;
- se non ci sono risultati o i dati sono incompleti, dichiararlo nella scena senza simulare un segnale.

I personaggi si alternano in modo riconoscibile, evitando una successione di monologhi identici. Il manifest dell'episodio collega ogni segmento al personaggio, al comando eseguito, all'output/PNG sorgente, al timestamp e alle versioni degli asset. Un PNG è un'immagine statica: non equivale da solo a un'animazione; eventuali movimenti o animazioni devono essere prodotti e verificati separatamente.

**Passaggio di fase:** la fase informativa iniziale termina alle **10:50** per la sessione europea e alle **15:30** per la sessione USA, sempre nel fuso IANA Europe/Rome. A quel punto la conduzione della ricerca pattern passa a George Colombo secondo la sezione 14. Questi sono orari di cambio rubrica, non orari di chiusura dell'intera rassegna. L'orario conclusivo complessivo resta da definire. Ogni dato di mercato deve riportare il timestamp reale dell'esecuzione e il riferimento al fuso orario italiano.

Il format è una specifica narrativa; non certifica che i comandi citati siano già integrati in /video, né che gli output possano essere acquisiti automaticamente. Tali capacità vanno testate prima di promettere automazione end-to-end.


## 12. Automazione temporale della rassegna — Europa e USA
La routine narrativa della sezione 11 deve distinguere sessione europea e sessione USA usando il fuso IANA Europe/Rome (non offset UTC fisso). Le soglie 10:50 EU e 15:30 USA sono passaggi editoriali a Colombo; non rappresentano l'orario finale del video.

### Sessione europea
- La fase iniziale europea termina alle **10:50 ora italiana**, quando la conduzione passa a George Colombo.
- Universo operativo: mercati europei e relativi strumenti pertinenti.
- Sequenza: conversazione iniziale con i quotidiani, ingresso di Elena, presentazione degli scanner realmente disponibili, visualizzazione dei PNG/output effettivi e approfondimenti informativi; alle 10:50 il passaggio a Colombo apre la fase pattern.

### Sessione USA
- La fase informativa USA termina alle **15:30 ora italiana**, quando la conduzione passa a George Colombo. L'orario iniziale della routine USA e l'eventuale orario di chiusura complessivo non sono fissati da questa regola.
- Riutilizzare la medesima struttura narrativa, i personaggi canonici, l'intro e le regole audio/visive.
- Universo operativo limitato ai **mercati USA**: titoli quotati negli USA, indici/ETF e strumenti di mercato statunitensi pertinenti, notizie e volumi riferiti alla sessione USA.
- Non mescolare titoli/candidati europei nella selezione operativa USA. Eventuali indicatori globali possono essere citati soltanto come contesto e chiaramente distinti dai candidati USA.
- Dopo le 15:30 la rassegna USA può proseguire con la rubrica pattern di Colombo; l'orario di chiusura complessivo resta da definire.

### Selettore automatico e vincoli
1. Leggere data e ora correnti nel fuso Europe/Rome.
2. Selezionare il profilo EUROPE_SESSION o USA_SESSION in base alla sessione richiesta e al mercato di riferimento; gestire il passaggio editoriale a Colombo alle soglie 10:50 EU e 15:30 USA.
3. Applicare a ogni profilo il relativo universo di ticker, mercati, indici, news e scanner; non trasferire candidati da una sessione all'altra.
4. Non inventare finestre di avvio o chiusura non ancora concordate. Fuori da un eventuale scheduler realmente implementato, non fingere che la routine sia stata eseguita automaticamente.
5. Il manifest deve registrare profilo/sessione, fuso Europe/Rome, mercato consentito, timestamp sorgente, orario reale di esecuzione e chiusura.
6. Usare esclusivamente output reali dei comandi e delle fonti effettivamente disponibili. Se dati, PNG o scanner mancano, dichiararlo e non inventare segnali, prezzi, probabilità o orari.
7. L'intro INTRO-VIDEO-DISCLAIMER, le Character/Voice/Location/Item Bible, la continuità dei personaggi e i controlli QA restano invariati in entrambe le sessioni.

**Stato:** specifica concordata da implementare. L'aggiornamento documentale non dimostra che scheduler, selettore temporale, filtri di mercato o acquisizione automatica degli output siano già attivi. Servono implementazione e test separati, inclusi test di cambio ora solare/legale e verifica della corretta esclusività EU/USA.


## 13. Ruolo di Elena: pipeline informativa vincolata ai ticker degli scanner
ELENA ARUTTOB è la responsabile dell'approfondimento informativo, non di una rassegna news generalista. Il suo lavoro parte esclusivamente dai ticker estratti dagli scanner nella sessione corrente e mantiene una corrispondenza uno-a-uno tra ticker, scanner e comando informativo associato.

### Abbinamenti obbligatori
- **/gap → /news:** per ogni ticker effettivamente restituito da /gap, invocare /news sul medesimo ticker. Elena riassume in italiano le notizie pertinenti, evidenzia eventuali catalizzatori e illustra possibili ripercussioni sul titolo, distinguendo fatti verificati, interpretazioni e incertezze.
- **/fake → /contesto:** per ogni ticker effettivamente restituito da /fake, invocare /contesto sul medesimo ticker. Elena sintetizza il contesto pertinente per leggere il movimento e valutare il possibile falso breakout, senza introdurre titoli estranei alla selezione.

### Filtri e controlli
1. Non avviare /news o /contesto su ticker non estratti dal rispettivo scanner nella sessione attiva.
2. Conservare ticker, mercato e sessione: l'approfondimento deve riguardare lo stesso strumento e la stessa finestra EU/USA dello scanner d'origine.
3. Filtrare le notizie per pertinenza effettiva al titolo; distinguere notizie societarie, risultati, guidance, eventi regolatori, corporate action e altri catalizzatori da commenti generici di mercato.
4. Presentare in italiano un abstract breve e comprensibile; conservare fonte, data/ora, lingua originale e indicazione di eventuale traduzione. Non confondere una traduzione automatica con una verifica indipendente.
5. Non dedurre causalità solo dalla coincidenza temporale tra notizia e movimento del prezzo. Esplicitare quando il collegamento è ipotetico o non dimostrato.
6. Se non esistono notizie o contesto pertinenti, se il comando fallisce o se la fonte non è verificabile, Elena lo dichiara chiaramente: nessun riempitivo e nessuna informazione inventata.
7. Registrare nel manifest ticker, scanner sorgente (/gap o /fake), comando associato (/news o /contesto), timestamp, fonti e stato di traduzione/validazione.

**Prerequisito tecnico:** gli abbinamenti /gap→/news e /fake→/contesto sono regole narrative e di orchestrazione concordate. Prima di attivarli automaticamente, verificare che i quattro comandi siano effettivamente disponibili, che /news e /contesto accettino il ticker come input e che i loro output possano essere acquisiti da /video. La documentazione non certifica ancora tale integrazione.



## 14. Passaggio di conduzione: Elena → George Colombo (regola aggiornata)
Questa sezione prevale sulle precedenti indicazioni temporali delle sezioni 11–13 quando descrivono una chiusura della rassegna prima dell'intervento di Colombo o un ruolo informativo continuativo di Elena.

### Fase iniziale — Elena Aruttob
- Elena approfondisce esclusivamente i ticker selezionati dagli scanner iniziali: **/gap → /news** e **/fake → /contesto**.
- Non fa una rassegna news generalista e non introduce ticker estranei agli output effettivi degli scanner.
- La sua fase termina al passaggio di conduzione: **10:50** nella sessione europea; **15:30** nella sessione USA.

### Fase pattern — George Colombo
- Dopo le **10:50** per i mercati europei e dopo le **15:30** per i mercati USA, George Colombo diventa il conduttore principale della ricerca dei pattern.
- Colombo è un fissato delle **medie mobili**: deve concentrarsi su incroci, pendenze, allineamento, distanza del prezzo dalle medie, configurazioni grafiche e conferme multi-timeframe.
- Deve distinguere pattern confermati, pattern in formazione e assenza di conferme; niente segnali o dati inventati.
- /candele, /kumo, /bands e /Cloud possono essere rappresentati soltanto quando il relativo comando/risultato è realmente disponibile e verificato. Il ruolo pattern non autorizza a fingere l'esecuzione di un comando.

### Outfit canonici di Colombo per comando
- **/Cloud:** impermeabile beige iconico, detective classico.
- **/bands:** sporco di grasso e sudato, in assetto da meccanico; salopette e utensili in evidenza se presenti nella scena.
- **/candele:** felice e soddisfatto; nessun costume aggiuntivo inventato.
- **/kumo e ricerca pattern:** impermeabile beige, look investigativo standard.
- Le varianti sono definite anche nella Character Bible, nella scheda di George Colombo e nell'Item Bible. Non dichiarare immagini master di outfit disponibili se non sono state effettivamente create e approvate.

### Fasce e calendario
- Tutti gli orari sono riferiti al fuso IANA Europe/Rome, con gestione automatica dell'ora solare/legale.
- La soglia europea di passaggio a Colombo è **10:50**.
- La soglia USA di passaggio a Colombo è **15:30**.
- La sessione USA mantiene l'universo di mercato USA; la sessione europea mantiene l'universo europeo. Non mescolare i candidati tra sessioni.
- Gli orari **10:01 (sessione europea)** e **15:01 (sessione USA)** non sono eliminati: restano slot riservati all'esecuzione/presentazione dei comandi `/gap` e `/fake`. Non indicano la chiusura della rassegna. Dopo i risultati, Elena svolge gli approfondimenti associati (`/gap` → `/news`; `/fake` → `/contesto`) fino al passaggio a Colombo. La rassegna complessiva prosegue dopo Colombo e termina alla chiusura del rispettivo mercato.
- La documentazione definisce il comportamento editoriale; scheduler, selettore temporale, invocazione dei comandi, acquisizione output e rendering restano da implementare e collaudare separatamente.

### Manifest e QA
Per ogni segmento registrare: sessione/mercato, timestamp reale, personaggio narrante, comando realmente eseguito, ticker/output sorgente, variante outfit, fonti e versione degli asset. Verificare che il cambio Elena→Colombo avvenga alla soglia corretta, che Elena non prosegua con news generaliste dopo il passaggio e che Colombo non attribuisca ai pattern conferme non presenti nei dati.



## 15. Assegnazione casuale dei presentatori iniziali
Per i segmenti narrativi dedicati a /gap e /fake, selezionare casualmente il presentatore tra **GIPO, IVO e FERNAN DALIO**. L'associazione con il quotidiano è fissa: GIPO/LeSòle24ore, IVO/PorcLeMonde, FERNAN DALIO/MdF. Evitare, se possibile, lo stesso presentatore in segmenti consecutivi. La randomizzazione si applica esclusivamente alla conduzione narrativa e non deve mai modificare o generare ticker, dati, prezzi, livelli, segnali o timestamp. Elena resta la responsabile di /news e /contesto nella prima fase; George Colombo assume la ricerca pattern dopo le soglie orarie definite nella sezione 14. Registrare nel manifest personaggio estratto, item associato, scanner e output sorgente.

## 18. Matrice ufficiale personaggi → comandi scanner (28 novembre 2026)

| Comando | Funzione | Personaggio narrante |
|---|---|---|
| `/frattale` | Analisi frattale | **ErMao Vontry** |
| `/SHORT` | Opportunità ribassiste | **ErMao Vontry** |
| `/trend` | Rotture delle trendline | **Stefan Inho** |
| `/LONG` | Opportunità rialziste | **Stefan Inho** |

### Vincoli di orchestrazione
1. Il router narrativo associa ciascun comando al personaggio indicato nella matrice; l'associazione è deterministica e non casuale.
2. Il personaggio viene selezionato solo dopo aver verificato che il comando sia disponibile e che l'esecuzione abbia prodotto un output utilizzabile.
3. L'output sorgente è l'unica base per ticker, prezzi, livelli, score, probabilità, motivazioni, segnali e timestamp. Non generare valori mancanti.
4. Per `/trend`, mostrare come rottura confermata soltanto una rottura che soddisfa i criteri reali dello scanner. Etichettare separatamente eventuali configurazioni in formazione o non confermate; non inserirle nella lista dei breakout confermati.
5. Il manifest di ogni episodio registra comando, personaggio, ticker, mercato/sessione, timestamp, output/PNG sorgente e versione degli asset.
6. Le assegnazioni non modificano la logica quantitativa degli scanner e non certificano la loro integrazione automatica nella pipeline video.

### Continuità personaggi
- **ErMao Vontry:** `/frattale` e `/SHORT`; fisico atletico scolpito, infradito e costume slip; italiano con accento portoghese marcato ma comprensibile. Direzione vocale originale carismatica, assertiva e ironica, con pause strategiche e frasi incisive; riferimento generale alle conferenze stampa di José Mourinho, senza imitarne la voce o le cadenze individuali.
- **Stefan Inho:** `/trend` e `/LONG`; capelli brizzolati, barba corta, statura più bassa di tutti gli altri. Outfit e voce concreta restano da definire/approvare.

Questa matrice si aggiunge ai ruoli già assegnati a Elena Aruttob, George Colombo e ai presentatori casuali GIPO, IVO e Fernan Dalio per `/gap` e `/fake`.

## 19. Copertura provvisoria delle fasce successive a George Colombo — ErMao e Stefan
Per coprire le fasce narrative che restano scoperte dopo il passaggio a George Colombo, la rassegna prosegue provvisoriamente con **ErMao Vontry** e **Stefan Inho**, utilizzando esclusivamente i quattro comandi già assegnati:

- **ErMao Vontry:** `/frattale` e `/SHORT`.
- **Stefan Inho:** `/trend` e `/LONG`.

### Alternanza e gestione delle fasce
1. Dopo la rubrica pattern di George Colombo, ErMao e Stefan si alternano nella conduzione delle fasce successive, fino alla conclusione dell'episodio/sessione che sarà definita in una successiva revisione.
2. In ciascun turno ErMao può presentare i risultati effettivi di `/frattale` e `/SHORT`; nel proprio turno Stefan può presentare i risultati effettivi di `/trend` e `/LONG`. L'ordine interno dei due comandi può seguire la disponibilità degli output, senza inventare esecuzioni.
3. L'alternanza è editoriale e non impone orari fissi, frequenze di scansione o un numero minimo di risultati: tali parametri restano da definire in base agli orari reali di esecuzione e alle capacità effettive del bot.
4. Se un comando non è disponibile, fallisce o non produce risultati utilizzabili, il personaggio non simula la rubrica: si può passare al comando successivo realmente disponibile e dichiarare l'assenza di risultati quando rilevante.
5. Le rubriche rispettano rigorosamente il mercato e la sessione selezionati: niente mescolanza tra candidati europei e USA. Ogni segmento conserva ticker, output, PNG, timestamp e mercato/sessione sorgente.
6. La conduzione di ErMao e Stefan copre provvisoriamente il tempo narrativo successivo a Colombo; non modifica le soglie Elena→Colombo (10:50 EU e 15:30 USA) e non stabilisce un orario di chiusura definitivo.
7. La presenza dei quattro comandi nella matrice editoriale non certifica che siano già collegati all'orchestratore `/video`: invocazione, acquisizione dei risultati e rendering devono essere implementati e collaudati.

Questa assegnazione è una copertura provvisoria delle fasce narrative scoperte, non l'introduzione di nuovi comandi o di nuovi personaggi.


## 20. Regola temporale definitiva — slot /gap e /fake, passaggio di conduzione e chiusura

Questa sezione consolida la sequenza temporale e prevale su ogni formulazione precedente incompatibile.

### Slot riservati agli scanner iniziali
- **10:01, sessione europea:** slot riservato ai comandi `/gap` e `/fake`.
- **15:01, sessione USA:** slot riservato ai comandi `/gap` e `/fake`.
- Questi orari restano validi e non vanno cancellati. Identificano gli slot dei due scanner, non la fine della rassegna e non il termine del lavoro di Elena.
- I comandi devono essere realmente eseguiti; output, ticker e timestamp vanno registrati. Se un comando non è disponibile o fallisce, non simulare il risultato.

### Approfondimenti di Elena
- Elena Aruttob prende in carico i ticker effettivamente emersi dagli scanner: `/gap` → `/news` e `/fake` → `/contesto`.
- Gli approfondimenti restano vincolati allo stesso ticker, mercato e sessione dello scanner d'origine; Elena non avvia ricerche generaliste o su ticker estranei.
- La fase di Elena termina al passaggio di conduzione, non agli slot 10:01/15:01.

### Passaggio a George Colombo
- **Europa: 10:50, ora di Roma (Europe/Rome).**
- **USA: 15:30, ora di Roma (Europe/Rome).**
- A queste soglie Elena passa il testimone a George Colombo, che conduce la ricerca pattern secondo le rubriche effettivamente disponibili.
- Le soglie sono cambi di conduzione, non orari di chiusura.

### Rubriche successive e fine rassegna
- Dopo Colombo, le rubriche di ErMao Vontry (`/frattale`, `/SHORT`) e Stefan Inho (`/trend`, `/LONG`) possono alternarsi senza un ordine rigido, scegliendo in base agli output reali disponibili e alle rispettive competenze.
- Non imporre una scaletta che costringa a eseguire o ripetere comandi privi di risultati; non inventare segnali, ticker, prezzi o timestamp.
- **La rassegna termina alla chiusura del rispettivo mercato** (sessione europea o USA). Non è previsto un orario anticipato di chiusura editoriale.
- Il manifest registra sessione, mercato, fuso `Europe/Rome`, slot pianificati, orari effettivi, comandi, output, ticker e timestamp sorgente.

Questa regola definisce il comportamento editoriale desiderato. Scheduler, esecuzione dei comandi, acquisizione degli output e orchestrazione automatica restano da implementare e testare separatamente: la documentazione non certifica che siano già operativi.


## 21. Libreria tecnica dei template di animazione — scene complete

La libreria tecnica è definita in `media/videos/animation/ANIMATION_BIBLE.md`, con catalogo in `media/videos/animation/templates/README.md` e scheda compilabile `SCENE_TEMPLATE.md`.

- Formato predefinito: **personaggio inserito in una scena completa con posa e ambientazione**; non un ritratto isolato su sfondo neutro.
- Ogni scena specifica ambiente, personaggio, posa iniziale/finale, azione, camera, oggetti, audio, sottotitoli, dati e transizioni.
- I template comuni sono AN-001…AN-010: ingresso, presenter talk, ascolto/reazione, spiegazione grafico, interazione oggetto, passaggio di conduzione, gag, dialogo a due, inserto grafico e chiusura.
- La pipeline deve distinguere micro-movimenti del personaggio, recitazione, azione, camera e grafica. Un semplice zoom/pan su immagine statica non vale come animazione del personaggio.
- Rispettare Character, Voice, Location e Item Bible; usare soltanto master realmente presenti e approvati. Se mancano, usare proposte marcate come tali.
- Specifica tecnica iniziale: scena master preferibilmente 16:9; output predefinito 640×360 (360p), 25 fps, MP4/H.264 + AAC; scene normalmente 3–12 secondi, salvo il disclaimer integrale che mantiene la durata necessaria.
- La prima prova raccomandata è AN-002 Presenter talk, poi AN-003 e AN-004 riutilizzando la stessa scena. Nessun template è TESTATO finché un render non è stato riprodotto e sottoposto a QA.
- Python/FFmpeg sono candidati per compositing, sincronizzazione, sottotitoli e rendering; per animazioni reali si dovrà selezionare e collaudare un metodo di rigging/keyframe o generazione clip. Nessun servizio esterno è assunto gratuito o già collegato.

Questa libreria definisce il progetto tecnico; non certifica che template, animazioni o orchestrazione siano già implementati.


## 22. Assegnazione canonica dei sette mercati ai personaggi — 28 novembre 2026

L'utente ha definito una corrispondenza uno-a-uno tra i sette mercati di riferimento coperti dal database storico/alimentazione BNP e i sette personaggi del cast:

| Mercato | Area | Personaggio referente |
|---|---|---|
| FTSE MIB | Italia | **GIPO** |
| FTSE Italia Mid Cap | Italia | **ERMAO VONTRY** |
| Dow Jones | Stati Uniti | **IVO** |
| S&P 500 | Stati Uniti | **FERNAN DALIO** |
| Nasdaq Composite | Stati Uniti | **STEFAN INHO** |
| DAX 40 | Germania | **ELENA ARUTTOB** |
| EURO STOXX 50 | Eurozona | **GEORGE COLOMBO** |

### Regole di applicazione
- Ogni personaggio è il referente narrativo/editoriale del mercato assegnato; la mappa è esclusiva e non va rimescolata per comodità di copione.
- La corrispondenza deve essere riportata nei manifest degli episodi, nei report di copertura storica e nei processi di alimentazione BNP, mantenendo identificativi e timestamp della fonte.
- L'assegnazione narrativa non implica che l'integrazione tecnica del database o di BNP sia già stata configurata: la corrispondenza va implementata e verificata nel codice e nei dati.
- La competenza di mercato non sostituisce le assegnazioni dei comandi e delle rubriche già definite. Se un comando produce strumenti appartenenti a un altro universo, il segmento deve rispettare il mercato effettivo del dato e dichiarare eventuali confronti, senza attribuire falsamente il ticker al mercato di riferimento del personaggio.
- Non confondere gli indici di riferimento con l'intero universo di strumenti sottostanti (azioni, ETF, futures e materie prime): la tabella definisce i sette mercati assegnati, non una lista esaustiva di ticker.
